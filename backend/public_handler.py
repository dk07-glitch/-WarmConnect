"""Login-free shared public fictional demo.

Separate table and IAM role; no access to previous users or private AWS records.
"""
import base64
import json
import os
import time
import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError
from hosted_common import respond, validate, string, stats
from matching_engine import recommend

table = boto3.resource("dynamodb").Table(os.environ["PUBLIC_TABLE"])
MAX_RECORDS = 100
TTL_SECONDS = 7 * 24 * 60 * 60

SHARED_OWNER = "public-shared#v1"
DEMO_CITIES = frozenset(("Agra","Ahmedabad","Amritsar","Bengaluru","Chandigarh","Chennai","Coimbatore","Dehradun","Delhi","Erode","Hyderabad","Jaipur","Jammu","Kolkata","Leh","Lucknow","Madurai","Manali","Mumbai","Mysuru","Ooty","Patna","Pune","Salem","Shimla","Srinagar","Tiruchirappalli","Tiruvannamalai","Tiruppur","Varanasi","Vellore"))

def public_records(owner):
    kwargs = {"KeyConditionExpression": Key("owner").eq(owner), "ConsistentRead": True, "Limit": 100}
    items = []
    # Bounded pagination; allow small concurrent-write overshoot without breaking reads.
    for _ in range(6):
        result = table.query(**kwargs)
        items.extend(result.get("Items", []))
        key = result.get("LastEvaluatedKey")
        if not key:
            break
        kwargs["ExclusiveStartKey"] = key
    d, r = [], []
    now = int(time.time())
    for item in items:
        if item.get("expiresAt", 0) <= now:
            continue
        public = {k: v for k, v in item.items() if k not in ("owner", "kind", "expiresAt")}
        (d if item["kind"] == "donation" else r).append(public)
    for group in (d, r):
        group.sort(key=lambda x: x["createdAt"], reverse=True)
    return d, r, len(d) + len(r)

def handler(event, context):
    owner = SHARED_OWNER
    path = event.get("rawPath", "")
    method = event.get("requestContext", {}).get("http", {}).get("method")
    try:
        if (method, path) not in {("GET", "/demo/dashboard"), ("GET", "/demo/donations"), ("GET", "/demo/requests"),
                                 ("POST", "/demo/donations"), ("POST", "/demo/requests"), ("POST", "/demo/match")}:
            return respond(404, message="Route not found")
        d, r, count = public_records(owner)
        if method == "GET":
            if path == "/demo/dashboard":
                return respond(200, {"donations": d, "requests": r, "stats": stats(d, r)})
            return respond(200, d if path == "/demo/donations" else r)
        raw = event.get("body") or ""
        if event.get("isBase64Encoded"):
            raw = base64.b64decode(raw, validate=True).decode("utf-8")
        if not isinstance(raw, str) or len(raw) > 12000:
            return respond(413, message="Request body too large")
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            return respond(400, message="Expected a JSON object")
        if path == "/demo/match":
            donation_id = string(payload, "donationId", limit=100)
            donation = next((item for item in d if item["id"] == donation_id and item["status"] == "Pending"), None)
            if not donation:
                return respond(404, message="Available donation not found")
            return respond(200, recommend(donation, r))
        if count >= MAX_RECORDS:
            return respond(409, message="The shared demo board is full. Try again after older records expire.")
        kind = "donation" if path == "/demo/donations" else "request"
        # Do not store or reflect arbitrary user-supplied names, notes, or owner fields.
        city = string(payload, "city", allowed=DEMO_CITIES)
        safe = {**payload, "name": "Demo Donor", "organization": "Demo Organization", "city": city, "notes": ""}
        item = validate(safe, kind)
        label = "Demo Donor" if kind == "donation" else "Demo Organization"
        item["name" if kind == "donation" else "organization"] = label + " " + item["id"][:8].upper()
        table.put_item(Item={**item, "owner": owner, "kind": kind, "expiresAt": int(time.time()) + TTL_SECONDS},
                       ConditionExpression="attribute_not_exists(id)")
        return respond(201, item, "Registered successfully")
    except (ValueError, UnicodeError) as exc:
        return respond(400, message=str(exc))
    except ClientError:
        return respond(503, message="Database unavailable. Please retry later.")
    except Exception:
        return respond(500, message="Unexpected server error")
