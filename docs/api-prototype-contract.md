# Yvelines experimental API — local prototype

The same service also exposes the [document assistant API](rag-api-contract.md). `/health` below checks only the DVF artifact, not document/Ollama readiness. The existing `/predict` contract is unchanged.

Status: dual scenarios approved by the user and implemented locally on 2026-10-06. A [local Next.js frontend](../web/README.md) now proxies `/api/predict` to this service and has passed real-model browser tests. No public deployment.

## Run and verification

```bash
.venv/bin/python -m pip install -r requirements.txt
# Build once from local frozen data; refuses to overwrite an existing artifact.
LOKY_MAX_CPU_COUNT=2 .venv/bin/python -m src.build_artifact
# Bind only to the local computer, not the public network.
LOKY_MAX_CPU_COUNT=2 .venv/bin/uvicorn api.main:app --host 127.0.0.1 --port 8000
```

- `GET /health`: 200 when the model is loaded; 503 otherwise. `POST /predict`: two labeled scenarios. Interactive schema: `/docs`.
- Artifact: ignored `models/dvf-demo-v1/pipeline.joblib` with training-only support metadata. Pipeline was refitted on the unchanged training snapshot, reproduced training metrics, and retained identical predictions after save/reload.
- Only locally generated trusted joblib files may be loaded. A checksum detects accidental corruption, not authenticity if an attacker can replace both artifact and metadata.
- No public listener was started. In-process HTTP smoke test with the real artifact returned health/predict 200. Twenty-nine tests pass, covering request validation, missing model, checksum-before-deserialization, bounds, scenario order, and existing data/model checks.
- A non-failing Starlette warning notes that its current TestClient httpx integration is deprecated; tests still pass with pinned httpx 0.28.1. Revisit before dependency upgrades.

Example request (illustrative inputs, not a verified listing):

```json
{
  "commune_code": "78646",
  "property_type": "apartment",
  "built_area_m2": 72,
  "main_rooms": 3,
  "area_basis": "dvf_built",
  "transaction_scope": "single_dwelling_full_ownership"
}
```

The local smoke test returned €526,274.55 without a recorded dependency and €498,349.90 with one. Values remain in scenario order, not sorted as a range. This illustrates why the difference cannot be interpreted as the value of adding a dependency.

## Intended use

- Local portfolio/demo estimation of recorded dwelling-plus-dependencies transaction prices, not an appraisal, profitability classifier, mortgage decision, or guaranteed current-market value.
- Preserve the evaluated model, training years, and target semantics; no retraining or 2025-driven tuning in this step.
- No customer identity, exact address, listing price, or raw transaction disclosure is needed.

## Request fields

| Field | Meaning | Validation |
|---|---|---|
| `commune_code` | Five-character INSEE code, not postal code | String; supported Yvelines commune/type pair |
| `property_type` | `apartment` or `house` | Map explicitly to Appartement/Maison |
| `built_area_m2` | Built area matching DVF `surface_reelle_bati` | Finite positive number; not silently treated as Carrez/habitable area |
| `main_rooms` | Number of main rooms, not bedrooms | Positive integer |
| `area_basis` | Explicit acknowledgement of compatible area semantics | Must be `dvf_built` |
| `transaction_scope` | Declared transaction scope | Must be `single_dwelling_full_ownership` |

Do not accept `valeur_fonciere`, price/m², price-review flags, or arbitrary model features from the client. Reject unexpected fields rather than silently ignoring them.

## Implemented support and refusal policy

- Reject invalid/missing fields, non-finite numbers, booleans supplied as numbers, non-integer room counts, and unknown property types.
- Reject commune/type pairs with fewer than 20 training observations; the count is an engineering guardrail, not proof of reliability. There are 180 qualifying pairs out of 409 in the current training snapshot.
- Require both recorded-dependency states to appear in the training commune/type group for dual simulations; 178 pairs qualify. This is a presence check, not statistical support for every feature combination.
- Derive area/room bounds separately for each supported commune/type pair from training data only; refuse outside those observed bounds. Global extrema are not the serving limits and no test-label thresholds are used.
- Marginal range checks cannot detect all unusual feature combinations. Keep that limitation visible; do not claim out-of-distribution detection is solved.
- Refuse special/partial-rights transactions, mixed/commercial or multiple-dwelling bundles when declared. The API cannot independently verify ownership rights or transaction composition.
- Do not provide a result if the user cannot supply compatible built-area semantics; resolve this in UI help rather than silently renaming habitable area.
- Malformed payload: HTTP 422; structurally valid but unsupported case: 422 with a stable reason code; missing/unverified model artifact: 503. Stack traces and raw invalid values are not exposed.

## Approved dependency scenarios

- Current model input `has_dependency` means a dependency row is recorded in DVF. False does not establish physical absence; it cannot honestly map straight to a physical garage/cellar yes/no question.
- Approved behavior for an ordinary demo user with no DVF record: return two explicitly labeled simulations, with the recorded-dependency feature false and true. Both predict total transaction value; neither estimates the independent value of a garage/cellar.
- These are alternative feature scenarios, not a confidence interval, not a minimum/maximum guarantee, and not a causal estimate of adding a dependency. Do not sort them into a range or automatically choose one.
- No single-result or user-supplied dependency flag is exposed in this version.

## Response and acceptance requirements

- Every successful response must carry EUR currency, experimental status, model/data version, and clear limitations. Avoid unsupported confidence percentages or good-deal probability.
- Proposed French notice: “Simulation expérimentale fondée sur des ventes passées. Ce résultat n’est pas une expertise immobilière et ne garantit pas le prix de vente actuel.”
- No raw training rows, transaction IDs, internal weights, or MAE in the end-user response by default.
- Test valid supported input, all refusal rules, unknown categories, correct feature order/names, and absence of target-derived inputs.
- Package the exact preprocessing/model together; load only a locally produced, hash-verified artifact. Verify a saved/reloaded prediction matches the evaluated pipeline before adding FastAPI.
- No public deployment until serving behavior, costs, privacy controls, and security are agreed. Existing 2025 metrics describe the original evaluation cohort, not this newly proposed restricted serving subset.
