import importlib
import json
import os
import sys
import types
import unittest
from unittest.mock import patch


class Table:
    def __init__(self):
        self.items = []
    def scan(self, **kwargs):
        if kwargs.get("Select") == "COUNT":
            return {"Count": len(self.items)}
        start = kwargs.get("ExclusiveStartKey", {}).get("offset", 0)
        end = start + 1
        result = {"Items": self.items[start:end]}
        if end < len(self.items):
            result["LastEvaluatedKey"] = {"offset": end}
        return result
    def put_item(self, Item, **kwargs):
        assert kwargs["ConditionExpression"] == "attribute_not_exists(id)"
        self.items.append(Item)


tables = {"donations": Table(), "requests": Table()}
for name, table in tables.items():
    table.name = name
def put_item(TableName, Item, **kwargs):
    tables[TableName].put_item({k: int(v["N"]) if "N" in v else v["S"] for k, v in Item.items()}, **kwargs)
sys.modules["boto3"] = types.SimpleNamespace(resource=lambda name: types.SimpleNamespace(Table=lambda name: tables[name]),
                                             client=lambda name: types.SimpleNamespace(put_item=put_item))
sys.modules["botocore"] = types.ModuleType("botocore")
sys.modules["botocore.exceptions"] = types.SimpleNamespace(ClientError=type("ClientError", (Exception,), {}))
os.environ.update(DONATIONS_TABLE="donations", REQUESTS_TABLE="requests")
api = importlib.import_module("aws_handler")


class ApiTests(unittest.TestCase):
    def setUp(self):
        for table in tables.values():
            table.items.clear()
        self.donation = dict(name="Fictional Donor", city="Coimbatore", pincode="641001",
                             item="Blankets", quantity=10, condition="New", delivery="Pickup required")
        self.request = dict(organization="Fictional Shelter", organizationType="Shelter",
                            city="Coimbatore", pincode="641001", beneficiaries=20,
                            item="Blankets", requiredQuantity=20, availableStock=3, urgency="Critical")

    def call(self, method, path, body=None):
        result = api.handler({"rawPath": path, "requestContext": {"http": {"method": method}},
                              "body": json.dumps(body) if body is not None else None}, None)
        return result["statusCode"], json.loads(result["body"])

    def test_health(self):
        self.assertEqual(self.call("GET", "/health")[0], 200)
    def test_donation_and_read(self):
        status, body = self.call("POST", "/donations", self.donation)
        self.assertEqual(status, 201)
        self.assertEqual(body["data"]["quantity"], 10)
        self.assertEqual(self.call("GET", "/api/donations/")[1]["data"][0]["id"], body["data"]["id"])
    def test_request_shortage_computed(self):
        status, body = self.call("POST", "/requests", {**self.request, "shortage": 0})
        self.assertEqual(status, 201)
        self.assertEqual(body["data"]["shortage"], 17)
    def test_dashboard_and_pagination(self):
        self.call("POST", "/donations", self.donation)
        self.call("POST", "/donations", self.donation)
        self.call("POST", "/requests", self.request)
        stats = self.call("GET", "/dashboard")[1]["data"]["stats"]
        self.assertEqual((stats["totalItems"], stats["totalShortage"], stats["criticalRequests"]), (20, 17, 1))
    def test_invalid(self):
        for body in ({**self.donation, "quantity": 0}, {**self.donation, "quantity": True},
                     {**self.donation, "pincode": "123"}, {**self.donation, "item": "Unknown"}):
            self.assertEqual(self.call("POST", "/donations", body)[0], 400)
        self.assertEqual(self.call("POST", "/requests", {**self.request, "availableStock": 20})[0], 400)
    def test_old_fields(self):
        body = dict(self.request)
        for new, old in (("organizationType","organization_type"), ("requiredQuantity","required_quantity"),
                         ("availableStock","available_stock")):
            body[old] = body.pop(new)
        self.assertEqual(self.call("POST", "/api/ngo-requests/", body)[0], 201)
    def test_unknown_route(self):
        self.assertEqual(self.call("GET", "/match")[0], 405)
    def test_match_route(self):
        _, d = self.call("POST", "/donations", self.donation)
        self.call("POST", "/requests", self.request)
        original = api.recommend
        with patch("aws_handler.recommend", wraps=original) as mocked:
            # Avoid real network during local test.
            mocked.side_effect = lambda donation, requests: original(
                donation, requests, lambda city: {"temperature": 8, "status": "available", "source": "Open-Meteo", "observedAt": "test"})
            status, response = self.call("POST", "/match", {"donationId": d["data"]["id"]})
        self.assertEqual(status, 200)
        self.assertEqual(response["data"]["matches"][0]["recommendedQuantity"], 10)
        self.assertEqual(response["data"]["eligibleShortage"], 17)
        self.assertEqual(len(tables["donations"].items), 1)
        self.assertEqual(tables["donations"].items[0]["quantity"], 10)
        self.assertEqual(self.call("POST", "/match", {"donationId":"missing"})[0], 404)

    def test_bad_json(self):
        response = api.handler({"httpMethod":"POST", "path":"/donations", "body":"{"}, None)
        self.assertEqual(response["statusCode"], 400)


if __name__ == "__main__":
    unittest.main()
