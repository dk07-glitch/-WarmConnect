# WarmConnect architecture

## Public AWS demo

```mermaid
flowchart TD
  Visitor[Visitor] --> UI[React UI on AWS Amplify Hosting]
  UI --> API[Amazon API Gateway]
  API --> Relief[AWS Lambda: public relief handler]
  API --> Coord[AWS Lambda: coordination handler]
  Relief --> DB[(DynamoDB public relief records)]
  Coord --> DB
  Coord --> Board[(DynamoDB coordination board)]
  Relief --> Weather[Open-Meteo weather]
  Coord --> Weather
  Relief --> Logs[Amazon CloudWatch]
  Coord --> Logs
```

CloudFormation defines resources in ap-south-1. IAM scopes the Lambda access. S3 stores frontend deployment artifacts for Amplify.

## Code map

| File | Responsibility |
| --- | --- |
| `backend/public_handler.py` | Login-free fictional donation, request, matching and dashboard API |
| `backend/hosted_common.py` | Shared hosted validation and helpers |
| `backend/matching_engine.py` | Urgency, weather and shortage scoring |
| `backend/coordination_handler.py` | Volunteer and simulated assignment API |
| `backend/coordination_engine.py` | Rule-based supply, needs, volunteer and supervisor agents |
| `backend/aws_handler.py` | Independent IAM-signed private API |
| `backend/hosted_handler.py` | Earlier protected hosted API |
| `backend/build_*_template.py` | Infrastructure template generators |
| `backend/*template.json` | Generated CloudFormation deployment templates |
| `backend/test_*.py` | Backend unit tests |

The JSON templates are infrastructure definitions, not local runtime data files. The public AWS demo stores shared fictional relief and coordination records in DynamoDB.

## Coordination workflow

1. **Supply Agent** determines remaining simulated donation quantities.
2. **Needs & Weather Agent** ranks same-city, same-item NGO shortages using urgency and weather.
3. **Volunteer Agent** selects compatible skills, available shift and capacity, preferring the lowest relative workload.
4. **Coordination Supervisor** commits a simulated task plan with optimistic version checking.

Completing a simulated activity releases volunteer workload and issues a sample certificate, downloadable as PDF in the browser. Matching alone does not reserve real stock. The coordination board reserves only simulated quantities. No generative AI or Bedrock is used.

## Demo boundaries

Public demo aliases are fictional and records expire after seven days. Do not enter personal data. Private/authenticated records use separate routes and storage. The public board is not suitable for actual relief operations, and sample certificates are not verified volunteering credentials.

## More information

- [Public AWS deployment](../backend/HOSTED.md)
- [Private AWS integration](../backend/README.md)
- [Frontend development](../frontend/README.md)
