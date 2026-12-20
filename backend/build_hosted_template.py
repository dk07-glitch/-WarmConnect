"""Generate separate AWS-hosted WarmConnect demo; never modifies private stack."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
def ref(n): return {"Ref": n}
def att(n, a): return {"Fn::GetAtt": [n, a]}
def sub(v): return {"Fn::Sub": v}
def resource(t, p, **kwargs): return {"Type": t, "Properties": p, **kwargs}
def bundle(handler="hosted_handler.py"):
    return "\n\n".join([(HERE/"matching_engine.py").read_text(), (HERE/"hosted_common.py").read_text(),
        (HERE/handler).read_text().replace("from hosted_common import respond, validate, string, stats\n","").replace("from matching_engine import recommend\n","")])
site = sub("https://demo.${Hosting.DefaultDomain}")
domain = sub("warmconnect-hacks-${AWS::AccountId}")
login = sub("https://warmconnect-hacks-${AWS::AccountId}.auth.${AWS::Region}.amazoncognito.com")
callback = sub("https://demo.${Hosting.DefaultDomain}/")
issuer = sub("https://cognito-idp.${AWS::Region}.amazonaws.com/${Users}")
headers = """customHeaders:
  - pattern: '**'
    headers:
      - key: 'X-Content-Type-Options'
        value: 'nosniff'
      - key: 'Referrer-Policy'
        value: 'no-referrer'
      - key: 'X-Frame-Options'
        value: 'DENY'
      - key: 'Permissions-Policy'
        value: 'camera=(), microphone=(), geolocation=()'
      - key: 'Content-Security-Policy'
        value: "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self' https://*.execute-api.ap-south-1.amazonaws.com https://*.auth.ap-south-1.amazoncognito.com; base-uri 'self'; frame-ancestors 'none'; object-src 'none'"
"""
r = {
 "Hosting": resource("AWS::Amplify::App", {"Name":"WarmConnect-hosted","Platform":"WEB","Description":"Login-free public demo and About page","CustomHeaders":headers}),
 "HostingBranch": resource("AWS::Amplify::Branch", {"AppId":att("Hosting","AppId"),"BranchName":"demo","Stage":"PRODUCTION","EnableAutoBuild":False}),
 "Artifacts": resource("AWS::S3::Bucket", {"PublicAccessBlockConfiguration":{"BlockPublicAcls":True,"IgnorePublicAcls":True,"BlockPublicPolicy":True,"RestrictPublicBuckets":True},
    "BucketEncryption":{"ServerSideEncryptionConfiguration":[{"ServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]},
    "LifecycleConfiguration":{"Rules":[{"Id":"ExpireBuildAssets","Status":"Enabled","ExpirationInDays":30}]}}, DeletionPolicy="Retain", UpdateReplacePolicy="Retain"),
 "ArtifactsPolicy": resource("AWS::S3::BucketPolicy", {"Bucket":ref("Artifacts"),"PolicyDocument":{"Version":"2012-10-17","Statement":[
    {"Effect":"Allow","Principal":{"Service":"amplify.amazonaws.com"},"Action":"s3:ListBucket","Resource":att("Artifacts","Arn"),"Condition":{"StringEquals":{"aws:SourceAccount":ref("AWS::AccountId"),"aws:SourceArn":sub("arn%3Aaws%3Aamplify%3A${AWS::Region}%3A${AWS::AccountId}%3Aapps%2F${Hosting.AppId}%2Fbranches%2Fdemo")}}},
    {"Effect":"Allow","Principal":{"Service":"amplify.amazonaws.com"},"Action":"s3:GetObject","Resource":sub("${Artifacts.Arn}/*"),"Condition":{"StringEquals":{"aws:SourceAccount":ref("AWS::AccountId"),"aws:SourceArn":sub("arn%3Aaws%3Aamplify%3A${AWS::Region}%3A${AWS::AccountId}%3Aapps%2F${Hosting.AppId}%2Fbranches%2Fdemo")}}},
    {"Effect":"Deny","Principal":"*","Action":"s3:*","Resource":[att("Artifacts","Arn"),sub("${Artifacts.Arn}/*")],"Condition":{"Bool":{"aws:SecureTransport":"false"}}}
 ]}}),
 "Users": resource("AWS::Cognito::UserPool", {"UserPoolName":"WarmConnectHostedUsers","UserPoolTier":"LITE","UsernameAttributes":["email"],"AutoVerifiedAttributes":["email"],
    "AdminCreateUserConfig":{"AllowAdminCreateUserOnly":True},"AccountRecoverySetting":{"RecoveryMechanisms":[{"Name":"verified_email","Priority":1}]},
    "Policies":{"PasswordPolicy":{"MinimumLength":12,"RequireLowercase":True,"RequireUppercase":True,"RequireNumbers":True,"RequireSymbols":True}},
    "EmailConfiguration":{"EmailSendingAccount":"COGNITO_DEFAULT"}}, DeletionPolicy="Retain", UpdateReplacePolicy="Retain"),
 "Client": resource("AWS::Cognito::UserPoolClient", {"UserPoolId":ref("Users"),"ClientName":"WarmConnectBrowser","GenerateSecret":False,
    "AllowedOAuthFlowsUserPoolClient":True,"AllowedOAuthFlows":["code"],"AllowedOAuthScopes":["openid","email"],
    "CallbackURLs":[callback],"LogoutURLs":[callback],"SupportedIdentityProviders":["COGNITO"],
    "ExplicitAuthFlows":["ALLOW_REFRESH_TOKEN_AUTH"],"PreventUserExistenceErrors":"ENABLED","EnableTokenRevocation":True,
    "AccessTokenValidity":1,"IdTokenValidity":1,"RefreshTokenValidity":1,
    "TokenValidityUnits":{"AccessToken":"hours","IdToken":"hours","RefreshToken":"days"}}),
 "LoginDomain": resource("AWS::Cognito::UserPoolDomain", {"UserPoolId":ref("Users"),"Domain":domain,"ManagedLoginVersion":1}),
 "Records": resource("AWS::DynamoDB::Table", {"BillingMode":"PAY_PER_REQUEST","AttributeDefinitions":[{"AttributeName":"owner","AttributeType":"S"},{"AttributeName":"id","AttributeType":"S"}],
    "KeySchema":[{"AttributeName":"owner","KeyType":"HASH"},{"AttributeName":"id","KeyType":"RANGE"}],"SSESpecification":{"SSEEnabled":True}},
    DeletionPolicy="Retain", UpdateReplacePolicy="Retain"),
 "Logs": resource("AWS::Logs::LogGroup", {"LogGroupName":"/aws/lambda/WarmConnectHostedBackend","RetentionInDays":7}),
 "Role": resource("AWS::IAM::Role", {"AssumeRolePolicyDocument":{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]},
    "Policies":[{"PolicyName":"ScopedDemoRecords","PolicyDocument":{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":["dynamodb:Query","dynamodb:PutItem"],"Resource":att("Records","Arn")},
    {"Effect":"Allow","Action":["logs:CreateLogStream","logs:PutLogEvents"],"Resource":sub("arn:${AWS::Partition}:logs:${AWS::Region}:${AWS::AccountId}:log-group:/aws/lambda/WarmConnectHostedBackend:*")}]}}]}),
 "Function": resource("AWS::Lambda::Function", {"FunctionName":"WarmConnectHostedBackend","Runtime":"python3.12","Handler":"index.handler","MemorySize":256,"Timeout":15,
    "Role":att("Role","Arn"),"Code":{"ZipFile":bundle()},"Environment":{"Variables":{"HOSTED_TABLE":ref("Records")}}}, DependsOn="Logs"),
 "Api": resource("AWS::ApiGatewayV2::Api", {"Name":"WarmConnectHostedAPI","ProtocolType":"HTTP","CorsConfiguration":{"AllowOrigins":[site],"AllowHeaders":["authorization","content-type"],"AllowMethods":["GET","POST","OPTIONS"],"MaxAge":600}}),
 "Jwt": resource("AWS::ApiGatewayV2::Authorizer", {"ApiId":ref("Api"),"Name":"VerifiedCognito","AuthorizerType":"JWT","IdentitySource":["$request.header.Authorization"],"JwtConfiguration":{"Issuer":issuer,"Audience":[ref("Client")]}}),
 "Integration": resource("AWS::ApiGatewayV2::Integration", {"ApiId":ref("Api"),"IntegrationType":"AWS_PROXY","IntegrationUri":att("Function","Arn"),"PayloadFormatVersion":"2.0","IntegrationMethod":"POST","TimeoutInMillis":15000}),
 "ApiLogs": resource("AWS::Logs::LogGroup", {"LogGroupName":"/aws/apigateway/WarmConnectHostedAPI","RetentionInDays":7}),
 "Stage": resource("AWS::ApiGatewayV2::Stage", {"ApiId":ref("Api"),"StageName":"$default","AutoDeploy":True,"DefaultRouteSettings":{"ThrottlingBurstLimit":5,"ThrottlingRateLimit":2},
    "AccessLogSettings":{"DestinationArn":att("ApiLogs","Arn"),"Format":json.dumps({"requestId":"$context.requestId","routeKey":"$context.routeKey","status":"$context.status"})}}),
 "Permission": resource("AWS::Lambda::Permission", {"Action":"lambda:InvokeFunction","FunctionName":ref("Function"),"Principal":"apigateway.amazonaws.com","SourceAccount":ref("AWS::AccountId"),
    "SourceArn":sub("arn:${AWS::Partition}:execute-api:${AWS::Region}:${AWS::AccountId}:${Api}/*/*/*")})
}
for key,path in {"Dashboard":"GET /dashboard","Donations":"GET /donations","Donate":"POST /donations","Requests":"GET /requests","Request":"POST /requests","Match":"POST /match"}.items():
    r[key+"Route"]=resource("AWS::ApiGatewayV2::Route", {"ApiId":ref("Api"),"RouteKey":path,"AuthorizationType":"JWT","AuthorizerId":ref("Jwt"),"AuthorizationScopes":["openid"],"Target":{"Fn::Join":["",["integrations/",ref("Integration")]]}})
# Anonymous public endpoints run in a separate Lambda and table. Existing JWT routes remain protected.
r.update({
 "PublicRecords": resource("AWS::DynamoDB::Table", {"BillingMode":"PAY_PER_REQUEST","AttributeDefinitions":[{"AttributeName":"owner","AttributeType":"S"},{"AttributeName":"id","AttributeType":"S"}],
    "KeySchema":[{"AttributeName":"owner","KeyType":"HASH"},{"AttributeName":"id","KeyType":"RANGE"}],
    "TimeToLiveSpecification":{"AttributeName":"expiresAt","Enabled":True},
    "OnDemandThroughput":{"MaxReadRequestUnits":50,"MaxWriteRequestUnits":20},
    "SSESpecification":{"SSEEnabled":True}}, DeletionPolicy="Retain", UpdateReplacePolicy="Retain"),
 "PublicLogs": resource("AWS::Logs::LogGroup", {"LogGroupName":"/aws/lambda/WarmConnectPublicDemo","RetentionInDays":7}),
 "PublicRole": resource("AWS::IAM::Role", {"AssumeRolePolicyDocument":{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]},
   "Policies":[{"PolicyName":"PublicDemoOnly","PolicyDocument":{"Version":"2012-10-17","Statement":[
      {"Effect":"Allow","Action":["dynamodb:Query","dynamodb:PutItem"],"Resource":att("PublicRecords","Arn")},
      {"Effect":"Allow","Action":["logs:CreateLogStream","logs:PutLogEvents"],"Resource":sub("arn:${AWS::Partition}:logs:${AWS::Region}:${AWS::AccountId}:log-group:/aws/lambda/WarmConnectPublicDemo:*")}
   ]}}]}),
 "PublicFunction": resource("AWS::Lambda::Function", {"FunctionName":"WarmConnectPublicDemo","Runtime":"python3.12","Handler":"index.handler","MemorySize":256,"Timeout":15,
   "Role":att("PublicRole","Arn"),"Code":{"ZipFile":bundle("public_handler.py")},"Environment":{"Variables":{"PUBLIC_TABLE":ref("PublicRecords")}}}, DependsOn="PublicLogs"),
 "PublicIntegration": resource("AWS::ApiGatewayV2::Integration", {"ApiId":ref("Api"),"IntegrationType":"AWS_PROXY","IntegrationUri":att("PublicFunction","Arn"),"PayloadFormatVersion":"2.0","IntegrationMethod":"POST","TimeoutInMillis":15000}),
 "PublicPermission": resource("AWS::Lambda::Permission", {"Action":"lambda:InvokeFunction","FunctionName":ref("PublicFunction"),"Principal":"apigateway.amazonaws.com","SourceAccount":ref("AWS::AccountId"),
  "SourceArn":sub("arn:${AWS::Partition}:execute-api:${AWS::Region}:${AWS::AccountId}:${Api}/*/*/demo/*")})
})
for key,path in {"Dashboard":"GET /demo/dashboard","Donations":"GET /demo/donations","Donate":"POST /demo/donations","Requests":"GET /demo/requests","Request":"POST /demo/requests","Match":"POST /demo/match"}.items():
    r["Public"+key+"Route"]=resource("AWS::ApiGatewayV2::Route", {"ApiId":ref("Api"),"RouteKey":path,"AuthorizationType":"NONE","Target":{"Fn::Join":["",["integrations/",ref("PublicIntegration")]]}})
template={"AWSTemplateFormatVersion":"2010-09-09","Description":"WarmConnect separate AWS-hosted public landing and account-isolated demo",
 "Metadata":{"AWSToolsMetrics":{"AWSAgentToolkit":"aws-cloudformation@3"},"com.aws.cloudformation.Context":{"must":["Keep private stack unchanged","Never expose private or other users' records","Public demo contains only structured fictional records in separate TTL table; existing data routes remain JWT protected"]}},
 "Resources":r,"Outputs":{k:{"Value":v} for k,v in {"SiteUrl":site,"ApiUrl":att("Api","ApiEndpoint"),"LoginDomain":login,"ClientId":ref("Client"),"PoolId":ref("Users"),"ArtifactsBucket":ref("Artifacts"),"AppId":att("Hosting","AppId"),"RecordsTable":ref("Records"),"PublicRecordsTable":ref("PublicRecords")}.items()}}
(HERE/"hosted_template.json").write_text(json.dumps(template,indent=2)+"\n")
