# WarmConnect AWS integration (private demo)

This guide covers the separate private IAM integration. It adapts Member 1's FastAPI/SQLite donation and NGO request functionality to a Python AWS Lambda handler and DynamoDB in Mumbai (ap-south-1). The original backend is preserved on the `legacy-main` branch under `Winterhacks/Backend`; no SQLite database files or real records were copied. The matching/weather team contribution is preserved on the member-3 branch (Intelligent_Matching). Its algorithm is adapted in matching_engine.py for live DynamoDB data instead of local JSON.

## Deployed resources

- CloudFormation stack: WarmConnect
- DynamoDB: WarmConnectDonations; WarmConnectRequests (string id partition key, on-demand)
- Lambda: WarmConnectBackend (Python 3.12)
- API Gateway HTTP API: WarmConnectPrivateAPI (all seven routes require AWS IAM signatures)
- CloudWatch logs: seven-day retention; no request bodies logged.

API base: https://49d2w5uw3d.execute-api.ap-south-1.amazonaws.com

Routes:
- GET /health — checks both tables
- GET /donations; POST /donations
- GET /requests; POST /requests
- GET /dashboard — stats, donations and requests
- POST /match — body {"donationId":"<existing-id>"}; live, read-only recommendation

Responses use JSON with success, message and data. The POST handler validates form fields and computes shortage on the server; it accepts both new camelCase and Member 1's snake_case NGO field names. Old path aliases are supported in the Lambda handler for direct invocation, but only the seven canonical routes above are exposed by API Gateway.

## Start the private demo locally (two terminals, Windows PowerShell)

Use an IAM identity with execute-api:Invoke permission on the seven WarmConnect routes. Do not put AWS credentials in JavaScript, GitHub, a Vite environment file, or a chat. Use fictional data only.

Terminal 1 (repository root, using the current source on `main` or the original `integration` branch):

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
npm.cmd ci
npm.cmd run dev -- --host localhost --port 5173 --strictPort
```

Open the URL Vite prints (normally http://localhost:5173/-WarmConnect/). The private AWS banner should appear. Register a fictional donation and request and check Dashboard. On Smart Matching, select the registered donation and click Find Recommendations. If the proxy or AWS login fails, the app shows a retryable connection error instead of silently writing local data. Remove .env.local to return to the original local demo. The default frontend build uses the local demo. The separate public AWS build uses `VITE_CLOUD_MODE=public`; see [HOSTED.md](HOSTED.md).

## Build and test

```powershell
python -m unittest discover -s backend -v
node --test frontend/src/api.test.js
cd frontend
npm ci
npm run build
npm run lint
```

Local tests use fake data stores/fetch. The deployed Lambda was separately tested against real DynamoDB using fictional records: health, successful donation/request writes, computed shortage, dashboard retrieval, and invalid payload rejection. Both synthetic test records were deleted. The donation and request browser flows were verified against their DynamoDB records. The matching route has additional unit coverage; run the private browser matching test after pulling the update.

## Infrastructure updates

Update aws_handler.py or matching_engine.py, then run python backend/build_template.py from the repository root. The generated template.json bundles the handler and matching engine in the single Python inline deployment package. Existing DynamoDB tables have explicit Retain policies; deleting the stack leaves the tables and records behind. CloudFormation can deploy/update the WarmConnect stack using the template (CAPABILITY_IAM). It is not safe to deploy production anonymously. Avoid deleting the stack unless data has been backed up and deletion is intended.

## Design limitations

This is a small, private, single-workspace hackathon demo. Dashboard reads scan the tables, capped at 1,000 records per table; the execution role permits only PutItem/Scan on the two project tables and scoped log writes. There is no multi-tenant isolation, end-user login, actual shipment allocation yet. Add identity, tenant-scoped queries and pagination before exposing shared data to the public; do not treat CORS alone as authorization. AWS services can incur usage-based charges even without a plan upgrade.

## Live matching design

- Source: existing DynamoDB donation and NGO request tables. No runtime data is loaded from or written to JSON files. API responses are JSON over HTTPS, not local files.
- For each selected donation, eligible requests must be pending, have a matching city and item, and have positive shortage (required quantity minus available stock).
- Based on the teammate's scoring, use urgency (Critical 50, High 45, Medium 30, Low 10), weather (up to 30), and shortage (up to 20). Sort by score before distributing and cap every recommendation at available donation quantity and actual shortage. Exact road distance is not calculated.
- The Lambda calls Open-Meteo's free educational/non-commercial weather endpoint with city name only. Current model temperature is credited to Open-Meteo (https://open-meteo.com/), CC BY 4.0. A short in-memory cache limits lookups. If weather cannot be retrieved it is explicitly unavailable and adds zero points; no fabricated temperature is used.
- Results are recommendations for one selected donation, not persistent allocations. Different donation previews may overlap until a coordinator confirms allocation. No donation/request is modified by matching, and no allocation_output.json is written.
- GitHub Pages uses clearly labelled simulated/local data. The private AWS integration uses the signed localhost proxy. The separate login-free public AWS demo uses isolated fictional records, as described in [HOSTED.md](HOSTED.md).
