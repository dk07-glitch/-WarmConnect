# WarmConnect public AWS demo

The public landing page is accessible to everyone. Donate, Request Support, Smart Matching and Dashboard require a verified Cognito account. This is a hackathon prototype: each account has separate fictional donations and NGO requests and can test the end-to-end matching algorithm; it is not a shared live charity marketplace. Never enter real donor, beneficiary or contact information. The existing private AWS stack, integration branch, and GitHub Pages deployment are independent.

## Architecture
Amplify Hosting (React static app) -> Cognito User Pool (email verification, OAuth authorization code with PKCE) -> API Gateway HTTP API (JWT authorizer, exact CORS origin) -> Lambda (Python validation and weather-aware matching) -> DynamoDB (per-Cognito-sub partition). Open-Meteo receives city names only; weather outages are labeled unavailable. Matching recommends distribution; it does not reserve stock.

## Infrastructure and build
Generate `hosted_template.json` with `python backend/build_hosted_template.py`, validate and deploy in ap-south-1 as a separate CloudFormation stack named WarmConnectHosted. Review the change set first. The stack outputs SiteUrl, ApiUrl, LoginDomain, ClientId, AppId and ArtifactsBucket. Set these public Vite build-time variables:
- VITE_CLOUD_MODE=hosted
- VITE_API_URL=ApiUrl
- VITE_COGNITO_DOMAIN=LoginDomain
- VITE_COGNITO_CLIENT_ID=ClientId

Run `npm ci` and `npm run build` in frontend. Upload the contents of dist to the private artifacts bucket and start an Amplify deployment of branch demo from that bucket. Never put credentials or access tokens in .env or GitHub. Default builds retain GitHub Pages base and local demo storage; private dev mode retains the localhost proxy. Hosted mode never uses localStorage for donor or NGO data. The access token is tab-scoped and expires; no refresh token is persisted.

## Demo
1. Open SiteUrl without login. Go to Donate; create an account or sign in.
2. Verify email through Cognito, then log in. Enter fictional donation and request with same city/item, available shortage.
3. View matching recommendation and dashboard. Sign out. Create another account only if necessary and verify it cannot see first account data.

The API rate limit is 2 requests/sec, burst 5, and approximately 100 records/account (concurrent writes may race near the quota); Cognito default email limits apply. Service usage may consume account free-tier credits. Do not upgrade the AWS account solely for this prototype. CloudFormation retains user pool, artifact bucket and records on stack deletion to avoid accidental data loss; clean up explicitly after your demo if desired.
