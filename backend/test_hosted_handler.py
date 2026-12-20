import json
import os
import sys
import types
import unittest
from unittest.mock import patch
from importlib import import_module

class FakeTable:
    def __init__(self): self.items = []
    def query(self, KeyConditionExpression, **kwargs):
        return {"Items":[r.copy() for r in self.items if r["owner"] == KeyConditionExpression[1]]}
    def put_item(self, Item, **kwargs): self.items.append(Item.copy())

class Key:
    def __init__(self, key): self.key = key
    def eq(self, value): return (self.key, value)

class HostedTests(unittest.TestCase):
    def setUp(self):
        self.table = FakeTable()
        sys.modules.pop("hosted_handler", None)
        module = types.SimpleNamespace(resource=lambda name: types.SimpleNamespace(Table=lambda name: self.table))
        with patch.dict(os.environ, {"HOSTED_TABLE": "test-hosted"}), patch.dict(sys.modules,{
            "boto3":module, "boto3.dynamodb":types.ModuleType("boto3.dynamodb"),
            "boto3.dynamodb.conditions":types.SimpleNamespace(Key=Key),
            "botocore.exceptions":types.SimpleNamespace(ClientError=type("ClientError",(Exception,),{}))}):
            self.api = import_module("hosted_handler")
        self.d = {"name":"Demo","city":"Coimbatore","pincode":"641001","item":"Blankets",
                  "quantity":20,"condition":"New","delivery":"Pickup required","owner":"victim"}
    def call(self, method, path, owner="alice", body=None, token_use="access"):
        claims = {"sub":owner,"token_use":token_use} if owner else {}
        event = {"rawPath":path,"requestContext":{"http":{"method":method},"authorizer":{"jwt":{"claims":claims}}},
                 "body":json.dumps(body) if body is not None else ""}
        z = self.api.handler(event, None)
        return z["statusCode"], json.loads(z["body"])
    def test_missing_or_id_token_denied(self):
        self.assertEqual(self.call("GET","/dashboard",None)[0],401)
        self.assertEqual(self.call("GET","/dashboard",token_use="id")[0],401)
    def test_account_isolation_and_spoof(self):
        status, response = self.call("POST","/donations",body=self.d)
        self.assertEqual(status,201)
        self.assertEqual(self.table.items[0]["owner"],"alice")
        self.assertNotIn("owner",response["data"])
        self.assertEqual(self.call("GET","/dashboard","bob")[1]["data"]["donations"],[])
        self.assertEqual(len(self.call("GET","/dashboard","alice")[1]["data"]["donations"]),1)
        self.assertEqual(self.call("POST","/match","bob",{"donationId":response["data"]["id"]})[0],404)
    def test_validation(self):
        self.assertEqual(self.call("POST","/donations",body={**self.d,"quantity":-1})[0],400)

if __name__=="__main__": unittest.main()
