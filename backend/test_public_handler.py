import importlib
import json
import os
import sys
import time
import types
import unittest
from unittest.mock import patch
from test_hosted_handler import FakeTable, Key

class PublicTests(unittest.TestCase):
    def setUp(self):
        self.table = FakeTable()
        sys.modules.pop("public_handler", None)
        module=types.SimpleNamespace(resource=lambda name: types.SimpleNamespace(Table=lambda name:self.table))
        with patch.dict(os.environ,{"PUBLIC_TABLE":"public-demo"}), patch.dict(sys.modules,{
            "boto3":module,"boto3.dynamodb":types.ModuleType("boto3.dynamodb"),
            "boto3.dynamodb.conditions":types.SimpleNamespace(Key=Key),
            "botocore.exceptions":types.SimpleNamespace(ClientError=type("ClientError",(Exception,),{}))}):
            self.api=importlib.import_module("public_handler")
        self.d={"name":"Private person","city":"Coimbatore","pincode":"641001","item":"Blankets","quantity":20,
                "condition":"New","delivery":"Pickup required","owner":"alice","notes":"private email@example.com"}
    def call(self,method,path,token=None,data=None):
        event={"rawPath":path,"headers":{"authorization":"Bearer "+token} if token else {},
               "requestContext":{"http":{"method":method}},"body":json.dumps(data) if data is not None else ""}
        result=self.api.handler(event,None)
        return result["statusCode"],json.loads(result["body"])
    def test_no_login_and_shared_records(self):
        self.assertEqual(self.call("GET","/demo/dashboard")[0],200)
        code,response=self.call("POST","/demo/donations","a"*64,self.d)
        self.assertEqual(code,201)
        self.assertEqual(self.table.items[0]["owner"],self.api.SHARED_OWNER)
        self.assertTrue(response["data"]["name"].startswith("Demo Donor "))
        self.assertEqual(response["data"]["notes"],"")
        self.assertNotIn("expiresAt",response["data"])
        self.assertEqual(len(self.call("GET","/demo/dashboard","b"*64)[1]["data"]["donations"]),1)
        self.assertEqual(len(self.call("GET","/demo/dashboard")[1]["data"]["donations"]),1)
    def test_ttl_and_protected_path(self):
        self.call("POST","/demo/donations",data=self.d)
        self.assertGreater(self.table.items[0]["expiresAt"],int(time.time()))
        self.table.items[0]["expiresAt"]=1
        self.assertEqual(self.call("GET","/demo/dashboard")[1]["data"]["donations"],[])
        self.assertEqual(self.call("GET","/dashboard")[0],404)
    def test_validation(self):
        self.assertEqual(self.call("POST","/demo/donations",data={**self.d,"quantity":-1})[0],400)
        self.assertEqual(self.call("POST","/demo/donations",data={**self.d,"city":"private home address"})[0],400)
if __name__=="__main__": unittest.main()
