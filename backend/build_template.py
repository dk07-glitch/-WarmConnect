"""Generate a self-contained CloudFormation template from aws_handler.py."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
def bundled_handler():
    # CloudFormation inline ZipFile creates index.py; bundle our pure matching
    # module and existing handler in one file without external runtime packages.
    engine = (HERE / "matching_engine.py").read_text()
    handler = (HERE / "aws_handler.py").read_text()
    handler = handler.replace("from matching_engine import recommend\n", "")
    return engine + "\n\n" + handler
def ref(name): return {"Ref": name}
def att(name, attr): return {"Fn::GetAtt": [name, attr]}
def sub(value): return {"Fn::Sub": value}
def table(name):
    return {"Type": "AWS::DynamoDB::Table", "DeletionPolicy":"Retain", "UpdateReplacePolicy":"Retain", "Properties": {
        "TableName": name, "BillingMode": "PAY_PER_REQUEST",
        "AttributeDefinitions": [{"AttributeName": "id", "AttributeType": "S"}],
        "KeySchema": [{"AttributeName": "id", "KeyType": "HASH"}],
        "Tags": [{"Key": "Project", "Value": "WarmConnect"}],
    }}
r = {
    "DonationsTable": table("WarmConnectDonations"),
    "RequestsTable": table("WarmConnectRequests"),
    "LambdaLogs": {"Type": "AWS::Logs::LogGroup", "Properties": {
        "LogGroupName": "/aws/lambda/WarmConnectBackend", "RetentionInDays": 7}},
    "BackendRole": {"Type": "AWS::IAM::Role", "Properties": {
        "AssumeRolePolicyDocument": {"Version":"2012-10-17","Statement":[
            {"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]},
        "Policies": [{"PolicyName":"WarmConnectDatabaseAndLogs","PolicyDocument":{
            "Version":"2012-10-17","Statement":[
                {"Effect":"Allow","Action":["dynamodb:PutItem","dynamodb:Scan"],
                 "Resource":[att("DonationsTable","Arn"),att("RequestsTable","Arn")]},
                {"Effect":"Allow","Action":["logs:CreateLogStream","logs:PutLogEvents"],
                 "Resource":sub("arn:${AWS::Partition}:logs:${AWS::Region}:${AWS::AccountId}:log-group:/aws/lambda/WarmConnectBackend:*")}
            ]}}],
    }},
    "BackendFunction": {"Type":"AWS::Lambda::Function","DependsOn":"LambdaLogs","Properties":{
        "FunctionName":"WarmConnectBackend","Description":"Private WarmConnect relief prototype API",
        "Runtime":"python3.12","Handler":"index.handler","MemorySize":256,"Timeout":15,
        "Role":att("BackendRole","Arn"),"Code":{"ZipFile":bundled_handler()},
        "Environment":{"Variables":{"DONATIONS_TABLE":ref("DonationsTable"),"REQUESTS_TABLE":ref("RequestsTable")}}
    }},
    "HttpApi":{"Type":"AWS::ApiGatewayV2::Api","Properties":{
        "Name":"WarmConnectPrivateAPI","ProtocolType":"HTTP",
        "Description":"IAM-authorized prototype. No anonymous access."}},
    "Integration":{"Type":"AWS::ApiGatewayV2::Integration","Properties":{
        "ApiId":ref("HttpApi"),"IntegrationType":"AWS_PROXY","IntegrationUri":att("BackendFunction","Arn"),
        "PayloadFormatVersion":"2.0","IntegrationMethod":"POST","TimeoutInMillis":15000
    }},
    "ApiLogs":{"Type":"AWS::Logs::LogGroup","Properties":{
        "LogGroupName":"/aws/apigateway/WarmConnectPrivateAPI","RetentionInDays":7}},
    "ApiStage":{"Type":"AWS::ApiGatewayV2::Stage","Properties":{
        "ApiId":ref("HttpApi"),"StageName":"$default","AutoDeploy":True,
        "DefaultRouteSettings":{"ThrottlingBurstLimit":5,"ThrottlingRateLimit":2},
        "AccessLogSettings":{"DestinationArn":att("ApiLogs","Arn"),"Format":json.dumps({
            "requestId":"$context.requestId","routeKey":"$context.routeKey","status":"$context.status",
            "responseLength":"$context.responseLength"})}
    }},
    "ApiInvokePermission":{"Type":"AWS::Lambda::Permission","Properties":{
        "Action":"lambda:InvokeFunction","FunctionName":ref("BackendFunction"),
        "Principal":"apigateway.amazonaws.com","SourceAccount":ref("AWS::AccountId"),
        "SourceArn":sub("arn:${AWS::Partition}:execute-api:${AWS::Region}:${AWS::AccountId}:${HttpApi}/*/*/*")
    }}
}
for name, route in {"Health":"GET /health","DonationList":"GET /donations","DonationCreate":"POST /donations",
                    "RequestList":"GET /requests","RequestCreate":"POST /requests","Dashboard":"GET /dashboard","Matching":"POST /match"}.items():
    r[name+"Route"]={"Type":"AWS::ApiGatewayV2::Route","Properties":{
        "ApiId":ref("HttpApi"),"RouteKey":route,"AuthorizationType":"AWS_IAM",
        "Target":{"Fn::Join":["",["integrations/",ref("Integration")]]}
    }}
for key in ("DonationsTable", "RequestsTable"):
    r[key]["Metadata"] = {"com.aws.cloudformation.Context": {
        "why":"Existing live relief records; reuse instead of local JSON",
        "must":["Keep table identity and string id key; retain on deletion or replacement"], "mutable":"change-with-constraints"}}
r["BackendFunction"]["Metadata"] = {"com.aws.cloudformation.Context": {
    "why":"AWS Lambda computes read-only recommendations using live DynamoDB records and city-level Open-Meteo weather",
    "must":["Keep the original donation/request/dashboard API contracts", "Never reserve or write records via matching", "No PII sent to weather provider"]}}
r["MatchingRoute"]["Metadata"] = {"com.aws.cloudformation.Context": {
    "why":"Compute recommendations for one selected donation from existing data",
    "must":["Require AWS_IAM authentication", "Use the existing Lambda integration"]}}
template = {"AWSTemplateFormatVersion":"2010-09-09",
            "Description":"WarmConnect donation, request and smart matching prototype; IAM-restricted with DynamoDB storage",
            "Metadata":{"AWSToolsMetrics":{"AWSAgentToolkit":"aws-cloudformation@3"},
                        "com.aws.cloudformation.Context":{"arch":"IAM HTTP API -> Lambda -> DynamoDB; weather from Open-Meteo",
                        "must":["No anonymous data routes", "Preserve existing table names and API URL"],
                        "ref":[{"at":"README.md","has":"Architecture, test flow, data safety"}]}},
            "Resources":r,"Outputs":{
                "ApiUrl":{"Value":att("HttpApi","ApiEndpoint")},
                "FunctionName":{"Value":ref("BackendFunction")},
                "DonationsTable":{"Value":ref("DonationsTable")},
                "RequestsTable":{"Value":ref("RequestsTable")}}}
(HERE/"template.json").write_text(json.dumps(template,indent=2)+"\n")
