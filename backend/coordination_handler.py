"""AWS API for the shared fictional volunteer coordination board."""
import os
import json
import base64
import time
import uuid
from decimal import Decimal
import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError
from hosted_common import respond, string, json_default
from matching_engine import recommend
from coordination_engine import (SKILLS, SHIFTS, MAX_VOLUNTEERS, MAX_ASSIGNMENTS, COORD_TTL,
    iso_now, active_workload, remaining_donations, coordinate, complete_assignment)

DEMO_CITIES = frozenset(("Agra","Ahmedabad","Amritsar","Bengaluru","Chandigarh","Chennai","Coimbatore","Dehradun","Delhi","Erode","Hyderabad","Jaipur","Jammu","Kolkata","Leh","Lucknow","Madurai","Manali","Mumbai","Mysuru","Ooty","Patna","Pune","Salem","Shimla","Srinagar","Tiruchirappalli","Tiruvannamalai","Tiruppur","Varanasi","Vellore"))
ddb = boto3.resource("dynamodb")
board_table = ddb.Table(os.environ["COORDINATION_TABLE"])
relief_table = ddb.Table(os.environ["RELIEF_TABLE"])
BOARD_ID = "shared-board-v1"

def read_board(now):
    item = board_table.get_item(Key={"id": BOARD_ID}, ConsistentRead=True).get("Item")
    version = int(item["version"]) if item else None
    state = item or {"id": BOARD_ID, "volunteers": [], "assignments": [], "lastPlan": None}
    state["volunteers"] = [v for v in state.get("volunteers", []) if int(v.get("expiresAt", 0)) > now]
    state["assignments"] = [a for a in state.get("assignments", []) if int(a.get("expiresAt", 0)) > now]
    if state.get("lastPlan") and int(state["lastPlan"].get("expiresAt", 0)) <= now:
        state["lastPlan"] = None
    return state, version

def write_board(state, version, now):
    state["version"] = (version or 0) + 1
    state["expiresAt"] = now + COORD_TTL
    # DynamoDB disallows float. Convert weather values to Decimal.
    item = json.loads(json.dumps(state, default=json_default), parse_float=Decimal)
    kwargs = {"Item": item}
    if version is None:
        kwargs["ConditionExpression"] = "attribute_not_exists(id)"
    else:
        kwargs["ConditionExpression"] = "#v = :v"
        kwargs["ExpressionAttributeNames"] = {"#v": "version"}
        kwargs["ExpressionAttributeValues"] = {":v": version}
    board_table.put_item(**kwargs)

def relief_data(now):
    args = {"KeyConditionExpression": Key("owner").eq("public-shared#v1"), "ConsistentRead": True, "Limit": 100}
    donations, requests = [], []
    for _ in range(6):
        page = relief_table.query(**args)
        for item in page.get("Items", []):
            if int(item.get("expiresAt", 0)) <= now:
                continue
            # Only existing fictional donation/request records are consumed.
            if item.get("kind") == "donation": donations.append(item)
            elif item.get("kind") == "request": requests.append(item)
        key = page.get("LastEvaluatedKey")
        if not key: break
        args["ExclusiveStartKey"] = key
    return donations, requests

def board_view(state, donations):
    assignments = state["assignments"]
    workload = active_workload(assignments)
    return {"volunteers": [{**v, "workload": workload[v["id"]],
                            "completed": sum(a["volunteerId"] == v["id"] and a["status"] == "Completed" for a in assignments)}
                          for v in state["volunteers"]],
            "assignments": sorted(assignments, key=lambda a:a["createdAt"], reverse=True),
            "donations": [{k:d[k] for k in ("id","name","city","item","quantity","remainingQuantity")}
                          for d in remaining_donations(donations, assignments) if d["status"]=="Pending"],
            "lastPlan": state.get("lastPlan"), "mode": "rule-based multi-agent demo"}

def selected_values(data, key, choices):
    value = data.get(key)
    if not isinstance(value, list) or not value or len(value) > len(choices) or any(not isinstance(x, str) or x not in choices for x in value):
        raise ValueError(f"Select at least one valid {key}")
    return list(dict.fromkeys(value))

def payload_of(event):
    raw = event.get("body") or ""
    if event.get("isBase64Encoded"): raw = base64.b64decode(raw, validate=True).decode("utf-8")
    if not isinstance(raw, str) or len(raw) > 8000: raise ValueError("Invalid request body")
    payload = json.loads(raw)
    if not isinstance(payload, dict): raise ValueError("Request must be an object")
    return payload

def handler(event, context):
    method = event.get("requestContext", {}).get("http", {}).get("method")
    path = event.get("rawPath", "")
    try:
        if (method, path) not in {("GET","/demo/coordination"), ("POST","/demo/coordination/volunteers"),
                                   ("POST","/demo/coordination/assign"), ("POST","/demo/coordination/complete")}:
            return respond(404, message="Route not found")
        now = int(time.time())
        state, version = read_board(now)
        donations, requests = relief_data(now)
        if method == "GET": return respond(200, board_view(state, donations))
        data = payload_of(event)
        if path.endswith("/volunteers"):
            if len(state["volunteers"]) >= MAX_VOLUNTEERS: return respond(409, message="Demo volunteer board is full.")
            capacity = data.get("capacity")
            if type(capacity) is not int or not 1 <= capacity <= 3: raise ValueError("Capacity must be 1–3 active tasks")
            vid = str(uuid.uuid4())
            volunteer = {"id": vid, "name": "Demo Volunteer " + vid[:8].upper(),
                         "city": string(data,"city",allowed=DEMO_CITIES), "skills": selected_values(data,"skills",SKILLS),
                         "availability": selected_values(data,"availability",SHIFTS), "capacity":capacity,
                         "createdAt":iso_now(), "expiresAt":now+COORD_TTL}
            state["volunteers"].append(volunteer)
            write_board(state,version,now)
            return respond(201, {"volunteer":volunteer,"board":board_view(state,donations)}, "Demo volunteer registered.")
        if path.endswith("/assign"):
            if len(state["assignments"]) >= MAX_ASSIGNMENTS: return respond(409, message="Demo assignment board is full.")
            plan = coordinate(string(data,"donationId",limit=100), string(data,"skill",allowed=SKILLS),
                              string(data,"shift",allowed=SHIFTS), donations,requests,state["volunteers"],
                              state["assignments"],now,recommend)
            state["assignments"].extend(plan["assignments"])
            state["lastPlan"] = {**plan, "createdAt":iso_now(), "expiresAt":now+COORD_TTL}
            write_board(state,version,now)
            return respond(200, {"plan":plan,"board":board_view(state,donations)},plan["message"])
        aid = string(data,"assignmentId",limit=100)
        index = next((i for i,a in enumerate(state["assignments"]) if a["id"]==aid), None)
        if index is None: return respond(404,message="Demo assignment not found or expired")
        original = state["assignments"][index]
        completed = complete_assignment(original)
        if original["status"] != "Completed":
            state["assignments"][index] = completed
            write_board(state,version,now)
        return respond(200, {"assignment":completed,"board":board_view(state,donations)}, "Demo activity completed.")
    except (ValueError, TypeError, UnicodeError) as exc:
        return respond(400,message=str(exc))
    except ClientError as exc:
        if exc.response.get("Error",{}).get("Code") == "ConditionalCheckFailedException":
            return respond(409,message="Another visitor changed the board. Refresh and try again.")
        return respond(503,message="AWS data service is temporarily unavailable. Retry shortly.")
    except Exception:
        return respond(500,message="Coordination service error")
