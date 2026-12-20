"""Standalone CloudFormation resource stack for volunteer coordination."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def ref(n): return {"Ref":n}
def att(n,a): return {"Fn::GetAtt":[n,a]}
def sub(s): return {"Fn::Sub":s}
def res(t,p,**other): return {"Type":t,"Properties":p,**other}
source="\n\n".join((HERE/f).read_text() for f in ("matching_engine.py","hosted_common.py","coordination_engine.py"))
handler=(HERE/"coordination_handler.py").read_text()
handler=handler.replace("from hosted_common import respond, string, json_default\n","").replace("from matching_engine import recommend\n","").replace("from coordination_engine import (SKILLS, SHIFTS, MAX_VOLUNTEERS, MAX_ASSIGNMENTS, COORD_TTL,\n    iso_now, active_workload, remaining_donations, coordinate, complete_assignment)\n","")
source+="\n\n"+handler
compile(source,"index.py","exec")
r={
 "CoordinationTable":res("AWS::DynamoDB::Table",{"BillingMode":"PAY_PER_REQUEST",
   "AttributeDefinitions":[{"AttributeName":"id","AttributeType":"S"}],
   "KeySchema":[{"AttributeName":"id","KeyType":"HASH"}],
   "TimeToLiveSpecification":{"AttributeName":"expiresAt","Enabled":True},
   "OnDemandThroughput":{"MaxReadRequestUnits":30,"MaxWriteRequestUnits":10},
   "SSESpecification":{"SSEEnabled":True}},DeletionPolicy="Retain",UpdateReplacePolicy="Retain"),
 "Logs":res("AWS::Logs::LogGroup",{"LogGroupName":"/aws/lambda/WarmConnectCoordination","RetentionInDays":7}),
 "Role":res("AWS::IAM::Role",{"AssumeRolePolicyDocument":{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]},
   "Policies":[{"PolicyName":"CoordinationOnly","PolicyDocument":{"Version":"2012-10-17","Statement":[
     {"Effect":"Allow","Action":["dynamodb:GetItem","dynamodb:PutItem"],"Resource":att("CoordinationTable","Arn"),
      "Condition":{"ForAllValues:StringEquals":{"dynamodb:LeadingKeys":["shared-board-v1"]}}},
     {"Effect":"Allow","Action":"dynamodb:Query","Resource":sub("arn:${AWS::Partition}:dynamodb:${AWS::Region}:${AWS::AccountId}:table/${ReliefTableName}"),
      "Condition":{"ForAllValues:StringEquals":{"dynamodb:LeadingKeys":["public-shared#v1"]}}},
     {"Effect":"Allow","Action":["logs:CreateLogStream","logs:PutLogEvents"],"Resource":sub("arn:${AWS::Partition}:logs:${AWS::Region}:${AWS::AccountId}:log-group:/aws/lambda/WarmConnectCoordination:*")}
   ]}}]}),
 "Function":res("AWS::Lambda::Function",{"FunctionName":"WarmConnectCoordination","Runtime":"python3.12","Handler":"index.handler","MemorySize":256,"Timeout":15,
     "Role":att("Role","Arn"),"Code":{"ZipFile":source},"Environment":{"Variables":{"COORDINATION_TABLE":ref("CoordinationTable"),"RELIEF_TABLE":ref("ReliefTableName")}}},DependsOn="Logs"),
 "Integration":res("AWS::ApiGatewayV2::Integration",{"ApiId":ref("ApiId"),"IntegrationType":"AWS_PROXY","IntegrationUri":att("Function","Arn"),"PayloadFormatVersion":"2.0","IntegrationMethod":"POST","TimeoutInMillis":15000}),
 "Permission":res("AWS::Lambda::Permission",{"Action":"lambda:InvokeFunction","FunctionName":ref("Function"),"Principal":"apigateway.amazonaws.com","SourceAccount":ref("AWS::AccountId"),
    "SourceArn":sub("arn:${AWS::Partition}:execute-api:${AWS::Region}:${AWS::AccountId}:${ApiId}/*/*/demo/coordination*")})
}
for key,path in {"Board":"GET /demo/coordination","RegisterVolunteer":"POST /demo/coordination/volunteers","Assign":"POST /demo/coordination/assign","Complete":"POST /demo/coordination/complete"}.items():
    r[key+"Route"]=res("AWS::ApiGatewayV2::Route",{"ApiId":ref("ApiId"),"RouteKey":path,"AuthorizationType":"NONE","Target":{"Fn::Join":["",["integrations/",ref("Integration")]]}})
out={"AWSTemplateFormatVersion":"2010-09-09","Description":"WarmConnect fictional volunteer coordination with four rule-based agents",
 "Metadata":{"AWSToolsMetrics":{"AWSAgentToolkit":"aws-cloudformation@3"},"com.aws.cloudformation.Context":{"must":["No access to private relief records","No Bedrock or generative AI charges","Public simulation only; certificates not official service proof"]}},
 "Parameters":{"ApiId":{"Type":"String","AllowedPattern":"[a-z0-9]+"},"ReliefTableName":{"Type":"String"}},
 "Resources":r,"Outputs":{"CoordinationTable":{"Value":ref("CoordinationTable")},"FunctionName":{"Value":ref("Function")}}}
(HERE/"coordination_template.json").write_text(json.dumps(out,indent=2)+"\n")
