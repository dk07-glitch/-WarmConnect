"""Shared validation contract for the hosted demo."""
import json
import re
import uuid
from datetime import datetime, timezone
from decimal import Decimal


ITEMS = ("Blankets", "Jackets", "Sweaters", "Winter Caps", "Socks", "Gloves")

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
