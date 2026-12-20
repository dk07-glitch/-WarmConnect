# WarmConnect

**Share warmth. Change lives.**

WarmConnect is a weather-aware winter-relief and humanitarian coordination prototype connecting donors, NGOs, shelters and volunteers. Built by **Team Nexora** for AWS Winter Hacks.

[Open the live AWS demo](https://demo.d1ljycupftdvgb.amplifyapp.com/) · [AWS architecture](docs/ARCHITECTURE.md) · [Deployment guide](backend/HOSTED.md)

## Features

- Register fictional winter-essential donations and NGO support requests.
- Smart matching ranks shortages by urgency, weather and item availability.
- Impact dashboard displays shared AWS-backed relief records.
- Register volunteers with skills, city, available shift and workload capacity.
- Four rule-based coordination agents recommend distribution and automatically assign volunteers.
- Simulate completion and download a sample volunteering certificate.
- About page credits all three team members.

The public demo is login-free and uses fictional data only. It does not coordinate actual deliveries or verify real volunteering credentials. The coordination agents are deterministic rules, not a large language model.

## Repository structure

```text
.
├── frontend/        React UI, styles, API client, PDF certificate and tests
│   ├── public/      Static assets
│   └── src/         Application pages and utilities
├── backend/         Python Lambda handlers, matching and coordination engines,
│                    CloudFormation templates, generators and unit tests
├── docs/            Architecture and system workflow
├── .github/         Existing GitHub Pages workflow
├── .gitignore       Excludes local dependencies, secrets and generated caches
└── README.md        Project overview
```

## AWS stack

The hosted demo runs in **ap-south-1 (Mumbai)** using Amplify Hosting, API Gateway, Lambda, DynamoDB, CloudFormation, IAM, CloudWatch and S3 deployment artifacts. Open-Meteo supplies live weather context. See [architecture](docs/ARCHITECTURE.md) for the data flow.

## Run the frontend locally

Install Node.js compatible with Vite 8, then:

```bash
cd frontend
npm ci
npm run dev
```

Open the URL shown in your terminal. The default local frontend is a separate simulated demo, not the live AWS board. Use the live AWS URL above to test all public cloud features, including volunteer coordination.

For AWS infrastructure and build instructions, see [public hosted deployment](backend/HOSTED.md). For the independent IAM-signed local integration, see [private integration guide](backend/README.md). Do not commit AWS credentials or environment secrets.

## Tests

From the repository root:

```bash
python -m unittest discover -s backend -v
node --test frontend/src/api.test.js frontend/src/certificate.test.js
cd frontend
npm ci
npm run lint
npm run build
```

## Team Nexora

Arunai Engineering College · Artificial Intelligence & Data Science · Final year

| Member | Responsibility | Profiles |
| --- | --- | --- |
| Sandhiya L | Backend & AWS | [LinkedIn](https://www.linkedin.com/in/Sandhiya-sandy-195505307) · [GitHub](https://github.com/sandhiya2444-oss) |
| Kavya S | Smart Matching & Weather | [LinkedIn](https://www.linkedin.com/in/kavya-s-489219329) · [GitHub](https://github.com/kavyakeerthi13) |
| Dheebak S | Frontend & Integration | [LinkedIn](https://www.linkedin.com/in/dheebak-s-110306d/) · [GitHub](https://github.com/dk07-glitch) |

## Branches

- `main`: complete current project source and organized documentation.
- `hosted`: hosted AWS demo source.
- `frontend`: existing GitHub Pages frontend deployment.
- `integration`: earlier private AWS integration.
- `member-3`: matching/team contribution history.
- `legacy-main`: archived original main branch (legacy nested folders and SQLite backend).
