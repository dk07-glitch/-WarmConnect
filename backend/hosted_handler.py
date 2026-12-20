"""Account-scoped public demo API. Only API Gateway JWT access tokens are accepted."""
import os
from boto3.dynamodb.conditions import Key
import boto3
from botocore.exceptions import ClientError
from hosted_common import respond, validate, string, stats
from matching_engine import recommend
import json
import base64

table = boto3.resource("dynamodb").Table(os.environ["HOSTED_TABLE"])
MAX_RECORDS = 100

def records(owner):
    data = table.query(KeyConditionExpression=Key("owner").eq(owner), ConsistentRead=True, Limit=MAX_RECORDS + 1)
    items = data.get("Items", [])
    if data.get("LastEvaluatedKey") or len(items) > MAX_RECORDS:
        raise ValueError("Demo record limit reached.")
    d, r = [], []
    for item in items:
        public = {k: v for k, v in item.items() if k not in ("owner", "kind")}
        (d if item["kind"] == "donation" else r).append(public)
    for group in (d, r):
        group.sort(key=lambda x: x["createdAt"], reverse=True)
    return d, r

def handler(event, context):
    ctx = event.get("requestContext", {})
    claims = ctx.get("authorizer", {}).get("jwt", {}).get("claims", {})
    owner = claims.get("sub")
    if not isinstance(owner, str) or not owner or len(owner) > 200 or claims.get("token_use") != "access":
        return respond(401, message="Sign in required")
    path = event.get("rawPath", "")
    method = ctx.get("http", {}).get("method")
    try:
        if (method, path) not in {("GET", "/dashboard"), ("GET", "/donations"), ("GET", "/requests"),
                                 ("POST", "/donations"), ("POST", "/requests"), ("POST", "/match")}:
            return respond(404, message="Route not found")
        d, r = records(owner)
        if method == "GET":
            if path == "/dashboard":
                return respond(200, {"donations": d, "requests": r, "stats": stats(d, r)})
            return respond(200, d if path == "/donations" else r)
        raw = event.get("body") or ""
        if event.get("isBase64Encoded"):
            raw = base64.b64decode(raw, validate=True).decode("utf-8")
        if not isinstance(raw, str) or len(raw) > 12000:
            return respond(413, message="Request body too large")
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            return respond(400, message="Expected a JSON object")
        if path == "/match":
            donation_id = string(payload, "donationId", limit=100)
            donation = next((item for item in d if item["id"] == donation_id and item["status"] == "Pending"), None)
            if not donation:
                return respond(404, message="Available donation not found")
            return respond(200, recommend(donation, r))
        if len(d) + len(r) >= MAX_RECORDS:
            return respond(409, message="Demo record limit reached")
        kind = "donation" if path == "/donations" else "request"
        item = validate(payload, kind)
        table.put_item(Item={**item, "owner": owner, "kind": kind}, ConditionExpression="attribute_not_exists(id)")
        return respond(201, item, "Registered successfully")
    except (ValueError, UnicodeError) as exc:
        return respond(400, message=str(exc))
    except ClientError:
        return respond(503, message="Database unavailable. Please retry later.")
    except Exception:
        return respond(500, message="Unexpected server error")
