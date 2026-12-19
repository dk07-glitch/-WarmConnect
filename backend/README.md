# WarmConnect AWS integration (private demo)

This branch starts from the working frontend, and adapts Member 1's FastAPI/SQLite donation and NGO request functionality to a Python AWS Lambda handler and DynamoDB in Mumbai (ap-south-1). The original backend remains on the main branch under Winterhacks/Backend; no SQLite database files or real records were copied. Member 2's matching/weather implementation is not yet present: the matching page remains explicitly labelled simulated.

## Deployed resources

- CloudFormation stack: WarmConnect
- DynamoDB: WarmConnectDonations; WarmConnectRequests (string id partition key, on-demand)
- Lambda: WarmConnectBackend (Python 3.12)
- API Gateway HTTP API: WarmConnectPrivateAPI (all six routes require AWS IAM signatures)
- CloudWatch logs: seven-day retention; no request bodies logged.

API base: https://49d2w5uw3d.execute-api.ap-south-1.amazonaws.com

Routes:
- GET /health — checks both tables
- GET /donations; POST /donations
- GET /requests; POST /requests
- GET /dashboard — stats, donations and requests

Responses use JSON with success, message and data. The POST handler validates form fields and computes shortage on the server; it accepts both new camelCase and Member 1's snake_case NGO field names. Old path aliases are supported in the Lambda handler for direct invocation, but only the six canonical routes above are exposed by API Gateway.

## Start the private demo locally (two terminals, Windows PowerShell)

Use an IAM identity with execute-api:Invoke permission on the six WarmConnect routes. Do not put AWS credentials in JavaScript, GitHub, a Vite environment file, or a chat. Use fictional data only.

Terminal 1 (repository root, after switching to integration branch):

```powershell
aws sts get-caller-identity --profile warmconnect
python -m pip install -r backend/requirements-local.txt
python backend/local_proxy.py --profile warmconnect --api-url https://49d2w5uw3d.execute-api.ap-south-1.amazonaws.com
```

If the CLI profile is not configured or its sign-in has expired, configure or renew it using AWS's official sign-in method first. The local proxy binds only to 127.0.0.1 and accepts the localhost:5173 frontend origin. It signs requests on the server with the selected profile; AWS credentials never go to the browser.

Terminal 2 (repository root):

```powershell
cd frontend
Copy-Item .env.example .env.local
npm ci
npm run dev -- --host localhost --port 5173 --strictPort
```

Open the URL Vite prints (normally http://localhost:5173/-WarmConnect/). The private AWS banner should appear. Register a fictional donation and request and check Dashboard. If the proxy or AWS login fails, the app shows a retryable connection error instead of silently writing local data. Remove .env.local to return to the original local demo. Production builds always use the existing local demo regardless of the env switch.

## Build and test

```powershell
python -m unittest discover -s backend -v
node --test frontend/src/api.test.js
cd frontend
npm ci
npm run build
npm run lint
```

Local tests use fake data stores/fetch. The deployed Lambda was separately tested against real DynamoDB using fictional records: health, successful donation/request writes, computed shortage, dashboard retrieval, and invalid payload rejection. Both synthetic test records were deleted. API Gateway routes are configured and IAM-protected; direct browser-to-API integration still needs an authenticated local smoke test.

## Infrastructure updates

Update aws_handler.py, then run python backend/build_template.py from the repository root. The generated template.json bundles the same handler. CloudFormation can deploy/update the WarmConnect stack using the template (CAPABILITY_IAM). It is not safe to deploy production anonymously. Avoid deleting the stack unless data has been backed up and deletion is intended.

## Design limitations

This is a small, private, single-workspace hackathon demo. Dashboard reads scan the tables, capped at 1,000 records per table; the execution role permits only PutItem/Scan on the two project tables and scoped log writes. There is no multi-tenant isolation, end-user login, actual shipment allocation, or live weather integration yet. Add identity, tenant-scoped queries, pagination, and matching before exposing shared data to the public; do not treat CORS alone as authorization. AWS services can incur usage-based charges even without a plan upgrade.
