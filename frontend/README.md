# WarmConnect frontend

React and Vite application for the WarmConnect winter-relief demo.

## Development

```bash
npm ci
npm run dev
```

Use the URL printed by Vite. On Windows PowerShell, use `npm.cmd` if script execution policy blocks npm.

- Default mode: simulated/local browser storage and the GitHub Pages base path `/-WarmConnect/`.
- Private local AWS mode: copy `.env.example` to `.env.local` and follow the [IAM-signed proxy guide](../backend/README.md).
- Public AWS mode: builds run with `VITE_CLOUD_MODE=public` and `VITE_API_URL` set to the API output from the public CloudFormation stack. The hosted site is at the root path and uses AWS data. CORS is restricted to the authorized hosted origin.

For the complete volunteer and coordination demo, use the [public AWS website](https://demo.d1ljycupftdvgb.amplifyapp.com/).

## Files

- `src/App.jsx`, `App.css`: navigation, home and shared design.
- `src/Donate.jsx`, `Request.jsx`, `Dashboard.jsx`, `Matching.jsx`: core relief workflow.
- `src/Coordination.jsx`, `Coordination.css`: volunteer and agent coordination screens.
- `src/About.jsx`, `team.js`: project and team information.
- `src/api.js`, `storage.js`, `matchingData.js`, `publicDemo.js`: cloud client and demo utilities.
- `src/certificate.js`: sample certificate PDF generation.

## Validate

```bash
node --test src/api.test.js src/certificate.test.js
npm run lint
npm run build
```
