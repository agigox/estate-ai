# EstateAI local frontend

Next.js App Router + TypeScript, implementing the approved [desktop Figma](https://www.figma.com/design/O301uymGXWDrYe3VYRM6Rk/Dashbaord?node-id=19-2) and [mobile Figma](https://www.figma.com/design/O301uymGXWDrYe3VYRM6Rk/Dashbaord?node-id=52-407).

## Run locally

Requires Node.js 22+ (verified with 26.5.0), Python dependencies, and the existing verified `models/dvf-demo-v1` artifact. See the [API contract](../docs/api-prototype-contract.md) for artifact setup.

From the repository root, start the API in one terminal:

```bash
LOKY_MAX_CPU_COUNT=2 .venv/bin/uvicorn api.main:app --host 127.0.0.1 --port 8000
```

In another terminal:

```bash
cd web
npm ci
APP_ORIGIN=http://127.0.0.1:3003 ./node_modules/.bin/next dev --hostname 127.0.0.1 --port 3003
```

Open **http://127.0.0.1:3003**. Port 3001 belongs to another application in this workspace. Both services bind only to loopback. Use Ctrl+C only in terminals you started to stop them.

For the built version, run `npm run build`, then `APP_ORIGIN=http://127.0.0.1:3003 ./node_modules/.bin/next start --hostname 127.0.0.1 --port 3003`. The default npm `dev`/`start` scripts still target 3001; use the explicit commands above here. See [current local evidence](../docs/local-evaluation.md) and [two-minute demo](../output/demo/README.md).

## Behavior and configuration

- Routes: `/` presents the product, `/simulateur` contains the existing price simulator, `/documents` contains the document assistant. The shared 240px sidebar reuses the North Star dark palette and full logo, links Accueil and both tools, marks the active page with `aria-current`, and returns home through the logo. At 900px and below, a Menu button opens a modal navigation drawer with Escape/close dismissal, focus restoration and background scroll locking. Saved properties and Settings remain unimplemented and are not shown.
- [Homepage Figma](https://www.figma.com/design/O301uymGXWDrYe3VYRM6Rk/Dashboard?node-id=78-329): desktop `78:330`, mobile `78:403`; North Star sidebar applied to the existing simulator and assistant designs. Reusable sidebar `82:482`, mobile closed header `82:667`, open menu `82:679`, and assistant mobile `83:410`. North Star unchanged.
- Browser → Next.js `/api/predict` → FastAPI `/predict`; no Python or artifact in the browser.
- `API_BASE_URL` defaults to `http://127.0.0.1:8000`; `APP_ORIGIN` defaults to `http://127.0.0.1:3001`. Both are server-only environment variables. Set `APP_ORIGIN` to the exact browser origin when changing host/port; do not trust forwarded client headers.
- Empty commune/surface/rooms and unchecked confirmations on first load; no example price is prefilled. Select a real compatible surface before confirming; Carrez/habitable values are not converted automatically.
- Native controls preserve keyboard behavior and associated labels. Figma's generic Simple Design System snippets had no import paths or matching installed source components; local semantic controls reproduce those slots. Inter is served locally through `@fontsource/inter`; no remote fonts or image assets.
- Requests time out after 10 seconds at the proxy and 15 seconds in the browser. Loading disables the form. Editing details clears old results. Errors preserve the inputs; unsupported cases show no price.
- Two prices retain scenario order and API labels/notices. Neither a confidence range nor a causal dependency premium. No good-deal score or internal ML metrics.
- This remains an experimental local demo: no public deployment, authentication, persistence, or rate limiting. Deployment requires a separate security/cost review.

## Commune catalog

`data/communes.json` contains 103 public commune names/codes, not transaction records. Generated from the local 2023 DVF snapshot and frozen model support (at least one dwelling type with both recorded-dependency states). Individual type, area and room support is still checked by the API. A listed commune is not a guarantee that every property is supported.

Regenerate from the repository root when the artifact/source snapshot changes:

```bash
.venv/bin/python data/export_web_communes.py
```

Provenance: DGFiP/DVF, 2023 department-78 source downloaded 2026-10-06, Licence Ouverte 2.0; model trained on 2022–2023. See [data provenance](../docs/dvf-yvelines-plan.md). No 2025 labels were used for this catalog.

## Verify

Current verification, 30 November 2026: 13 web tests, TypeScript, production build and 12 browser tests pass; root Python suite has 48 passing tests. Counts in the older frontend implementation notes below are historical.

```bash
npm run typecheck
npm test
npm run build
# Start FastAPI, Ollama and the built frontend on 3003 first.
npx playwright test --config playwright.documents.config.ts
```

- Verified: 7 contract/proxy tests; 5 headed Chrome browser tests, including live inference, real area refusal, mocked outage/retry, malformed responses, required confirmations, keyboard focus, and stale-result clearing.
- Desktop/mobile screenshots reviewed against Figma; no horizontal overflow at 390px or 320px. Additional surface help, 44px controls, and complete API notices are deliberate usability differences.
- Browser tests require Google Chrome installed. The default `test:e2e` command targets 3001; do not use it while that port belongs to another application. The explicit configuration above tests the existing site on 3003. Screenshots/traces are ignored under `test-results/`.
- Root Python suite: 31 passing tests. No model retraining or backend logic changes in this frontend step.

## Document assistant

`/documents` implements the [Figma assistant](https://www.figma.com/design/O301uymGXWDrYe3VYRM6Rk/Dashboard?node-id=73-169), including the updated SVG logo. Select one of four fictional PDFs, ask a question, and read the answer with filename/page evidence. Initial, loading, abstention, validation and retry states are supported. Inputs are preserved on failure; editing either input clears the old result. No upload or persistent conversation is implemented.

The browser calls same-origin `POST /api/documents/ask`, which forwards to FastAPI `/documents/ask` using server-only `API_BASE_URL`. The proxy validates both the payload and returned evidence, refuses evidence from another document, uses a 130-second timeout for local generation, and does not expose backend diagnostics. The browser waits at most 140 seconds. See [API setup](../docs/rag-api-contract.md) for PDFs and Ollama.

For this workspace, port 3001 is occupied by another application. Run without interrupting it:

```bash
APP_ORIGIN=http://127.0.0.1:3003 ./node_modules/.bin/next dev --hostname 127.0.0.1 --port 3003
```

Open `http://127.0.0.1:3003/documents`. Start FastAPI on 8000 and Ollama on 11434 separately. `/health` checks the DVF artifact only.

Verification: `npm test` (13 tests), `npm run typecheck`, `npm run build`. With the app already running on 3003 and the real backend/model available, run `npx playwright test --config playwright.documents.config.ts` for all 12 browser checks. To check an existing release, set `ESTATEAI_BASE_URL` to its origin and run `npm run test:v1` for the six live checks. They include navigation at 320px and 390px, both real price scenarios, refusal of an unsupported surface, an answer with a citation and a missing-information response. The original default Playwright config still targets 3001; do not use it while that port belongs to another application.
