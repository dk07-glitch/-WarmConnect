"""WarmConnect private hackathon API. AWS Lambda proxy event (v1/v2)."""
import base64
import json
import os
import re
import uuid
from datetime import datetime, timezone
from decimal import Decimal

import boto3
from botocore.exceptions import ClientError
from matching_engine import recommend

ITEMS = ("Blankets", "Jackets", "Sweaters", "Winter Caps", "Socks", "Gloves")
ddb = boto3.resource("dynamodb")
ddb_client = boto3.client("dynamodb")
donations = ddb.Table(os.environ["DONATIONS_TABLE"])
requests = ddb.Table(os.environ["REQUESTS_TABLE"])


def json_default(value):
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    raise TypeError("Unsupported value")


def respond(status, data=None, message="OK"):
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "application/json",
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
        },
        "body": json.dumps({"success": status < 400, "message": message, "data": data},
                           default=json_default),
    }


def string(data, key, *, limit=100, optional=False, allowed=None):
    value = data.get(key, "" if optional else None)
    if not isinstance(value, str):
        raise ValueError(f"{key} must be text")
    value = value.strip()
    if (not value and not optional) or len(value) > limit:
        raise ValueError(f"{key} must contain valid text (maximum {limit} characters)")
    if allowed is not None and value not in allowed:
        raise ValueError(f"Invalid {key}")
    return value


def integer(data, key, minimum=1):
    value = data.get(key)
    if type(value) is not int or not minimum <= value <= 100000:
        raise ValueError(f"{key} must be a whole number from {minimum} to 100000")
    return value


def validate(data, kind):
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object")
    data = dict(data)
    for old, new in (("organization_type", "organizationType"),
                     ("required_quantity", "requiredQuantity"),
                     ("available_stock", "availableStock")):
        if old in data and new not in data:
            data[new] = data[old]
    result = {
        "id": str(uuid.uuid4()),
        "city": string(data, "city"),
        "pincode": string(data, "pincode", limit=6),
        "item": string(data, "item", allowed=ITEMS),
        "notes": string(data, "notes", optional=True, limit=500),
        "status": "Pending",
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    if not re.fullmatch(r"[1-9][0-9]{5}", result["pincode"]):
        raise ValueError("Enter a valid six-digit Indian PIN code")
    if kind == "donation":
        result.update(name=string(data, "name"), quantity=integer(data, "quantity"),
                      condition=string(data, "condition", allowed=("New", "Like New", "Good - Used")),
                      delivery=string(data, "delivery", allowed=("Pickup required", "Self drop-off")))
    else:
        result.update(organization=string(data, "organization"),
                      organizationType=string(data, "organizationType", allowed=(
                          "NGO", "Shelter", "Community Center", "Charitable Trust")),
                      beneficiaries=integer(data, "beneficiaries"),
                      requiredQuantity=integer(data, "requiredQuantity"),
                      availableStock=integer(data, "availableStock", 0),
                      urgency=string(data, "urgency", allowed=("Low", "Medium", "High", "Critical")))
        if result["availableStock"] >= result["requiredQuantity"]:
            raise ValueError("Available stock must be less than required quantity")
        result["shortage"] = result["requiredQuantity"] - result["availableStock"]
    return result


def all_records(table):
    # This small, IAM-restricted prototype uses bounded scans. Do not expose
    # shared records publicly. For production, query a tenant-scoped index.
    result = []
    kwargs = {"ConsistentRead": True, "Limit": 100}
    while True:
        page = table.scan(**kwargs)
        result.extend(page.get("Items", []))
        if len(result) > 1000:
            raise ValueError("Prototype dataset limit reached; use a paginated API")
        key = page.get("LastEvaluatedKey")
        if not key:
            break
        kwargs["ExclusiveStartKey"] = key
    return sorted(result, key=lambda row: row.get("createdAt", ""), reverse=True)


def stats(d, r):
    return {
        "totalDonations": len(d),
        "totalRequests": len(r),
        "totalItems": sum(x["quantity"] for x in d),
        "totalShortage": sum(x["shortage"] for x in r),
        "beneficiaries": sum(x["beneficiaries"] for x in r),
        "criticalRequests": sum(x["urgency"] == "Critical" for x in r),
        "organizations": len({x["organization"].casefold() for x in r}),
    }


def handler(event, context):
    method = event.get("requestContext", {}).get("http", {}).get("method") or event.get("httpMethod", "")
    path = (event.get("rawPath") or event.get("path") or "/").rstrip("/") or "/"
    path = {"/api/donations": "/donations", "/api/ngo-requests": "/requests",
            "/api/requests": "/requests", "/api/dashboard": "/dashboard"}.get(path, path)
    try:
        if path == "/health" and method == "GET":
            donations.scan(Limit=1, Select="COUNT")
            requests.scan(Limit=1, Select="COUNT")
            return respond(200, {"database": "DynamoDB", "status": "connected"})
        if path == "/" and method == "GET":
            return respond(200, {"service": "WarmConnect", "mode": "private prototype"})
        if path == "/dashboard" and method == "GET":
            d, r = all_records(donations), all_records(requests)
            return respond(200, {"stats": stats(d, r), "donations": d, "requests": r})
        if path == "/match":
            if method != "POST":
                return respond(405, message="Method not allowed")
            raw = event.get("body") or ""
            if event.get("isBase64Encoded"):
                raw = base64.b64decode(raw, validate=True).decode("utf-8")
            if not isinstance(raw, str) or len(raw) > 12000:
                return respond(413, message="Request body too large")
            payload = json.loads(raw)
            if not isinstance(payload, dict):
                return respond(400, message="Expected a JSON object")
            donation_id = string(payload, "donationId", limit=100)
            donation = next((d for d in all_records(donations)
                             if d.get("id") == donation_id and d.get("status") == "Pending"
                             and d.get("quantity", 0) > 0), None)
            if not donation:
                return respond(404, message="Available donation not found")
            return respond(200, recommend(donation, all_records(requests)))
        if path in ("/donations", "/requests"):
            table = donations if path == "/donations" else requests
            if method == "GET":
                return respond(200, all_records(table))
            if method == "POST":
                raw = event.get("body") or ""
                if event.get("isBase64Encoded"):
                    raw = base64.b64decode(raw, validate=True).decode("utf-8")
                if not isinstance(raw, str) or len(raw) > 12000:
                    return respond(413, message="Request body too large")
                item = validate(json.loads(raw), "donation" if path == "/donations" else "request")
                ddb_client.put_item(TableName=table.name,
                                    Item={k: {"N": str(v)} if type(v) is int else {"S": v}
                                          for k, v in item.items()},
                                    ConditionExpression="attribute_not_exists(id)")
                return respond(201, item, "Registered successfully")
            return respond(405, message="Method not allowed")
        return respond(404, message="Route not found")
    except (ValueError, UnicodeError) as error:
        return respond(400, message=str(error))
    except ClientError:
        # Avoid exposing AWS internals or user data in response/logs.
        print("WarmConnect datastore operation failed")
        return respond(503, message="Database unavailable. Please retry later.")
    except Exception:
        print("WarmConnect unexpected error")
        return respond(500, message="Unexpected server error")
