# Project Context

## RAG regression after the surface synonym fix

- The learner added `superficie` → `surface` in `search_words`. The [live FastAPI rerun](docs/rag-reserve-results-superficie.json) passed 8/8 on the same questions, PDFs and Ollama model as the [original 7/8 evaluation](docs/rag-reserve-results-2026-11-30.json). R8 now retrieves 92 m² in the first passage and cites the Saint-Germain PDF on page 1.
- Reviewed seven cited answers and one correct abstention. R6 had no matching passages, so the API returned the missing-information message directly. All 17 RAG unit and API tests passed.

## Portfolio evidence checkpoint — 2026-11-30

- Repository-verified: both independent paths work locally; 48 Python tests, 13 web tests, typecheck, build and 12 browser tests passed. Existing uncommitted edits preserved.
- Reproduced frozen 2025 DVF evaluation: 12,407 sales, model MAE €67,988.79 versus baseline €104,309.45; shareable aggregate report in `docs/dvf-holdout-2026-11-30.json`.
- New RAG reserve formulations: 7/8 reviewed passes; R8 misses the surface synonym and abstains despite an available answer. No prompt/retrieval/model tuning. Same known fictional corpus; consumed set is now regression coverage.
- Added evaluation runner/cases/raw evidence, French portfolio/interview sheet, two-minute local demo and five real screenshots. Current entry point: `docs/local-evaluation.md`.
- Public deployment, external link availability, present Figma/Notion state and business adoption not verified in this iteration. No external writes, provisioning or commit. Earlier postponed architecture notes below are historical where implemented code supersedes them.

## V1 release review — 2026-11-30

- The built app on port 3003 passed local desktop/mobile checks against the real API. The Versailles simulator returned €526,274.55 and €498,349.90 in scenario order. The assistant cited page 1 for two bedrooms and abstained on the Sartrouville construction year.
- The [release guide](docs/v1-release.md) records two costed Paris hosting options, trusted model checksums, release checks and teardown. The public URL and cloud behavior still need verification after a hosting decision.

## Latest checkpoint — 2026-11-26

- Closed the RAG engineering milestone after the learner explained that Ollama sees only the passages selected by retrieval. A price passage does not supply the Versailles bedroom count even if the correct PDF contains it. Updated the English Notion milestone. Next, review the local interface and plan AWS hosting and cost.

- Pushed implementation commit `6117ea5` to public `agigox/estate-ai`, branch `master`; remote SHA verified. Added the repository URL as the first line of the YouTube description and verified Studio reported all changes saved. YouTube requires one-time channel verification before external links become clickable; the URL is present as text. No deployment.

- Published the 85-second RAG demo publicly on the Amine Tabou YouTube channel: https://youtu.be/GeeIf2HMI60 (Studio confirmed Public/Published). User authorized committing and pushing the current implementation to the existing public https://github.com/agigox/estate-ai repository and adding its URL to the video description. Pre-push checks: 48 Python tests, 13 frontend tests, 11 browser checks (including real APIs), typecheck and production build pass. No application deployment.

- Recorded the real UI/Next.js/FastAPI/Ollama flow with English captions and no audio. User approved shortening the originally planned two-minute demo: final `output/demo/estateai-rag-demo.mp4` is 85.000 seconds, H.264, 1440×1000, 3,377,754 bytes; full decode and five representative frames verified. Versailles bedrooms/citation and Sartrouville construction-year abstention are actual API responses; only pauses were trimmed. Script, raw capture, subtitles and evidence log are in `output/demo/`. User explained provenance and abstention; retrieval/context understanding has been explained but not independently checked. No public upload, deployment or commit.

- RAG documentation synchronized: `milestones/06-rag-document-assistant/README.md` covers implementation, theory distinctions, setup, verified 20/20 development evaluation and limits; root README now reflects completed evaluation. Created and read back English Notion notes under AI & Machine Learning: https://app.notion.com/p/4249244020c6812881ebfb30a49d5f78. Existing course and certification content preserved. The source hash still matches the final evaluation; extraction remains eight pages/31 chunks. Remaining required closure: understanding check and two-minute demo recording. Optional translations, commit and deployment are not completed.
- RAG fixes verified: normalize disponible/disponibles/disponibilité/disponibilités on question and passage tokens; preserve PDF text. Prompt requests a factual sentence plus source ID; code resolves IDs to exact retrieved filename/page and rejects unknown IDs or invented PDF names. Final live API rerun: 15/15 factual answers with correct citations, 5/5 missing-information abstentions, 20/20 strict; 48 root tests pass. Final evidence: `docs/rag-api-evaluation-2026-11-26-fixed.json`; two intermediate 19/20 attempts retained separately (invented filename, then citation-only answer). Tuned development set, not a general-accuracy claim. Next: milestone README/English Notion, understanding check and two-minute demo; no frontend/Figma/deployment changes in this fix.

- Live RAG API evaluation completed: all 20 requests returned 200; 14/15 factual answers, 5/5 missing-information abstentions, 18/20 strict answer-and-citation passes. Results, evidence and manual review saved in `docs/rag-api-evaluation-2026-11-26.json`. Q10 correct fact but missing filename in generated citation (UI evidence has filename); Q15 false abstention because keyword retrieval returns no chunks for `disponible` while PDF uses `disponibilité`. No inference code changed during evaluation. Next: focused fixes and reevaluation, then milestone README/Notion, understanding check and two-minute demo. This is the reused development set, not independent accuracy evidence.

- Navigation correction: replaced the newly introduced horizontal menu with the existing North Star sidebar identity in current Figma screens first, then Next.js. Accueil/Simulateur/Assistant documentaire only; original full logo exported locally, 240px dark sidebar and active item. Mobile uses a Menu button and native modal drawer with Escape/close, focus restoration and resize dismissal. Figma open-menu state `82:679`, assistant mobile `83:410`; North Star fingerprint remains `760170191`. 13 web tests, all 11 browser checks (including the focused navigation rerun), typecheck/build passed; desktop and mobile screenshots reviewed. Earlier header-menu notes below are superseded.

- Homepage/navigation verified: `/` presents the two existing capabilities, simulator moved to `/simulateur`, assistant remains `/documents`. Shared header uses the updated logo linking home, active-page navigation and mobile wrapping; simulator and backend logic unchanged. Figma desktop/mobile homepage board `78:329` added and existing headers updated; North Star `1:2` preserved. Browser screenshots reviewed at desktop/mobile sizes; 13 frontend tests, 11 browser tests, typecheck and production build pass. See `web/README.md` for routes and verification.
- Next.js implemented: `/documents` and same-origin `/api/documents/ask`, with explicit four-file selection, question validation, no-cache proxy, 130-second upstream timeout, safe error mapping and evidence restricted to the selected filename. Inputs survive outages; changes clear previous answers. Added the user's updated Figma SVG logo to both screens and a footer link from the simulator; estimator and prediction endpoint logic are unchanged.
- Local app runs on `http://127.0.0.1:3003` with matching `APP_ORIGIN`; port 3001 belongs to Toprac and was not changed. Real browser request through Next.js → FastAPI → Ollama returned two bedrooms with Versailles filename/page. This is one smoke case, not the pending 20-question API evaluation.
- Verification: 13 frontend unit/contract tests, nine Chrome browser tests (four assistant and five existing simulator tests), TypeScript and production build passed. Desktop/mobile screenshots reviewed; no overflow at 390px or 320px. Logo is the original exported SVG, stored locally rather than a temporary Figma URL. No Python logic or dependency changes in this UI step.

- Figma verified on 2026-11-26: added document-assistant board `73:169` in `O301uymGXWDrYe3VYRM6Rk`, initial screen `73:171`, answered screen `73:207`, plus loading, missing-information, service-error/retry and invalid-question states. Editable Inter text and reusable form/control instances; no rasterized UI. Protected North Star `1:2` retained the same 132-descendant structural/content fingerprint before and after creation. The later Next.js implementation is recorded above.

- Repository-verified: `src/rag.py` and `POST /documents/ask` implement explicit-file keyword retrieval, local Ollama generation and returned filename/page passages. Four sample PDFs produce eight pages and 31 chunks. This is not hybrid retrieval or automatic document routing.
- API review added declared pypdf/Ollama dependencies, reusable RAG and endpoint tests, and response validation inside the controlled 503 boundary. All 45 root tests pass, including 11 new tests. `/predict` behavior remains unchanged. Contract/setup/errors/limits: `docs/rag-api-contract.md`.
- User-reported live Swagger checks passed: grounded answer 200, missing information 200, unknown document 422, invalid input 422, unreachable Ollama 503 and recovery 200; `/predict` returns both scenarios with 200. Automated generation tests mock Ollama; the historical notebook 17/20 score is not a fresh API evaluation.
- API review was followed by the Figma addition above. Full API quality evaluation, milestone README, English Notion, understanding check and two-minute demo remain pending. No Notion update, deployment or commit performed in this checkpoint.

## Latest checkpoint — 2026-11-25

- User authorized direct notebook repair/verification to stop the fragmented cell-editing loop. Current user edits already removed the global-index overwrite and placed retrieval before generation; preserved those changes. Added selected-source assertion and no-evidence abstention, clarified keyword-vs-semantic scope, and saved fresh-kernel outputs.
- Verified selected-document keyword pipeline with local Ollama `qwen2.5:7b`: 14/15 correct answerable facts, 5/5 missing-information abstentions, 17/20 strict answer-and-citation passes. Q3 lacks citation, Q6 lacks filename, Q15 incorrectly abstains on availability. Earlier Q2/Q3/Q12 retrieval failures now produce correct facts; do not claim a perfect evaluation or hybrid search.
- Full notebook nbconvert execution and 34 root tests passed. Frozen answers and review: `docs/rag-evaluation-2026-11-25.json`; run/limits/handoff: `docs/rag-notebook-checkpoint.md`. These results use explicit selected filenames and a tuned development set; not a fair isolated comparison with automatic global semantic retrieval.
- Notebook wiring/reproducibility checkpoint complete, retrieval quality still limited. Next: user understanding check and reusable API design carrying source metadata, then Figma before Next.js. Milestone README, English Notion, optional translations, UI and demo recording remain pending; no external updates, deployment or commit performed.

## Latest checkpoint — 2026-10-07

- User requested review and correction of `notebooks/06-rag-document-assistant.ipynb`. The final overlap fragment only assigned a temporary string; it did not rebuild chunks. The old merge and token-check cells could use stale state. Reordered the notebook, integrated 50-word/10-word-overlap chunking, removed superseded merge/rebuild experiments, and validate actual property-prefixed token lengths before encoding. Preserved extraction/search teaching steps and all 20 questions; cleared obsolete outputs.
- Verified from a fresh Python process: 4 PDFs, 8 pages, 31 chunks, longest embedding input 114 tokens (limit 128), embeddings shape (31, 384). Added an input snapshot check to reject stale embeddings in `ask_documents`. Local generation is user-selected Ollama `qwen2.5:7b`; MLX was discussed but not selected.
- Baseline from user-shared answers: 19/20 (14/15 answerable, 5/5 missing). Fresh full execution against local Ollama completed: overlap run scores 17/20 by manual answer/citation review (12/15 answerable, 5/5 missing). Questions 2 (bedrooms), 3 (Versailles price), and 12 (Poissy DPE) abstained incorrectly. Bedroom retrieval still excludes the answer. Overlap is a failed improvement experiment, not a resolved retrieval fix; diagnose remaining failures before advancing. This is a tuned development set, not independent production evidence.
- Required remaining workflow: retrieval/evaluation and understanding check → reusable API → current-product Figma before Next.js → UI tests → milestone README and project `docs/`, context/TODO → English Notion → optional AR/FR translations → two-minute recording → commit only on request. No claim of completed Figma/Notion updates or deployment.

## Latest checkpoint — 2026-10-06

- Current priority (user-approved): learn a real-estate document RAG demo step by step before deployment, preserving the existing simulator. Only the initial document step is implemented: four fictional French property PDFs in `output/pdf/`, two pages each, with visible fictional-data warnings, filenames and page numbers; all eight pages rendered/reviewed and text extraction verified. Reproducible authoring source: `output/pdf/generate_samples.py` (ReportLab, separate from application dependencies).
- Next guided step: extract one PDF page by page while retaining filename/page metadata. Retrieval, generated answers, Next.js document UI, 15 answerable + 5 missing-information evaluation cases, setup documentation and a two-minute demo recording remain pending. No LLM provider, vector store or cloud service selected. No deployment or commit authorized. This supersedes the immediate deployment-planning next step below, not the paused MLCC status.
- Repository/browser-verified: Next.js frontend implemented in `web/` against current Figma; local same-origin `/api/predict` proxy calls the existing FastAPI without changing the model. Initial inputs are empty and confirmations unchecked; loading, refusal, outage/retry, malformed-response handling and stale-result clearing implemented. 103 public commune names generated reproducibly from local DVF/model support; individual predictions remain API-validated. See `web/README.md`.
- Frontend verification: 7 TypeScript contract/proxy tests, 5 Chrome browser tests (live model predictions and real area refusal; mocked outage/malformed response), typecheck, production build, desktop/mobile screenshot review and 320px/390px overflow checks passed. Root Python suite: 31 tests pass. Local ports: API 8000, frontend 3001; port 3000 belonged to another process and was left untouched. No public deployment or commit.
- Current next step: user review of the local frontend, then hosting/cost/security/teardown decisions before deployment. MLCC learning remains paused. This supersedes the earlier “frontend pending” checkpoints below.
- Figma externally verified: current-product frame `19:2` in `O301uymGXWDrYe3VYRM6Rk` now matches the experimental DVF API; French commune/type/built-area/main-room fields, explicit area/scope confirmations, two labeled scenarios, and limitations replace synthetic good-deal content. Added mobile `52:407` and loading/error/not-covered state board `52:499`. Editable layers and Inter fonts verified; desktop/mobile/state screenshots checked after layout repairs. North Star `1:2` unchanged. These are design mockups, not a working frontend; illustrative prices are rounded from the documented local API example. Frontend must start with unchecked confirmations and no result, then show results only after a successful request.
- User approved dual labeled DVF dependency scenarios. Local FastAPI implemented (`api/main.py`, `src/inference.py`); `/health` and `/predict` tested with a real, locally built artifact. 29 tests pass. No public server or deployment, no frontend yet.
- `src/build_artifact.py` refits the frozen evaluated pipeline on unchanged 2022–2023, reproduces training metrics, and verifies exact save/reload predictions. Artifact/metadata ignored under `models/dvf-demo-v1/`; dependencies pinned.
- Serving refuses unsupported commune/type pairs, training-range violations, incompatible area/scope acknowledgements, malformed/extra fields, and unavailable models. 178 training groups support both dependency states. Responses label both scenarios, never a confidence interval or causal garage/cellar valuation; see `docs/api-prototype-contract.md`.
- Current next step: frontend scope/design and integration against this local API. Keep experimental limitations visible; hosting/cost/security and public deployment remain undecided.
- Draft serving contract: `docs/api-prototype-contract.md`. Inputs: INSEE commune, property type, compatible built area, main rooms. Proposed training-only support: >=20 sales per commune/type (180 supported pairs), per-pair observed feature bounds; no production guarantee.
- Dependency decision resolved by dual scenarios above; physical garage/cellar presence is still not equivalent to DVF-recorded dependency.
- Frozen 2025 evaluation completed: all 12,407 selected sales retained; model MAE €67,988.79, median absolute error €40,010.11 versus baseline €104,309.45/€65,000. Settings and 2022–2023 training unchanged; training metrics reproduced; 21 tests pass. See `docs/dvf-regression.md` and local `regression-v1/holdout_metrics.json`.
- Next: serving-scope and acceptance decisions before packaging/API. Apartments MAE €51,822.26, houses €95,847.30, unseen parcels €87,500.77; flagged prices remain worse than baseline. Experimental only, not production-ready. 2025 has now been scored and must not be reused for tuning as an independent test.
- Latest experiment: `notebooks/dvf_regression.py` trains fixed absolute-error histogram gradient boosting on 2022–2023 with training-only one-hot encoding. Full-2024 MAE €69,806.68, median absolute error €41,791.35 versus baseline €107,038.79/€65,875; 20 tests pass. See `docs/dvf-regression.md`.
- Parcel-unseen validation MAE €91,978.57; flagged-record MAE €430,571.09 (worse than baseline). Validation checkpoint preceded the holdout evaluation above. No serving artifact, API, or deployment.
- Latest experiment: `notebooks/dvf_baseline.py` fits medians on 2022–2023 and evaluates 2024 only. MAE: global €152,758.12; property type €138,267.69; commune/type €107,038.79 (median absolute error €65,875). No holdout file read; all 10,323 validation sales retained. Report: `docs/dvf-baseline.md`; 18 unit tests pass.
- Baseline checkpoint superseded by the feature-based experiment above; target-quality limitations remain unresolved.
- Current data checkpoint: 2022–2025 DVF files acquired and audited; 50,624 bundled-sale candidates (2022: 15,995; 2023: 11,899; 2024: 10,323; 2025: 12,407). `data/audit_dvf.py` reproduces coverage/schema/ID checks and price-review files; nine cleaning tests pass.
- 305 prices flagged using diagnostic bands only, none removed. Extreme €0.15 and €467.2m records demonstrate unresolved target-quality issues; do not call this training-ready. Detailed hashes and findings in `docs/dvf-yvelines-plan.md`.
- Experimental policy v1 implemented: preserve all price flags with no clipping/exclusion; feature allowlist excludes target-derived fields. `data/split_dvf.py` creates 27,894 training / 10,323 validation / 12,407 holdout rows and a hash manifest; 13 tests pass. Planned first experiment: median baseline and absolute-error regression, fitting on training years only.
- First median-baseline experiment is now complete (see latest result above). Exceptional-sale semantics remain unresolved and block production claims. 2025 quality labels were inspected during data auditing, so do not call it a pristine untouched test set; no 2025 model evaluation yet.
- Decided by the user: prioritize product V1 over completing the MLCC course. Scope: France, Yvelines (78), apartments and houses, sale-price estimation.
- Active sequence: real data and evaluated model → FastAPI → Next.js frontend → deployment. Hosting, budget, and provisioning remain undecided; no commit authorized.
- Milestone 05 remains in progress but paused; Milestones 06–12 are deferred, not completed. Resume when the user says “on reprend les milestones”, starting with unfinished 05 work.
- Repository-verified: categorical generator and CSV exist; the saved 05 notebook currently contains only the initial toy DataFrame. Cleaning to 399 rows and the 319/80 split were reported in conversation, not verified in the saved notebook. Encoding/training/evaluation remain unverified.
- Selected source for investigation: DGFiP DVF via data.gouv.fr's geolocated departmental CSVs, Licence Ouverte 2.0. Source review and proposed acquisition/cleaning plan: `docs/dvf-yvelines-plan.md`.
- Repository-verified: DVF 2025 department 78 downloaded to ignored `data/raw/dvf/2026-10-06/2025/78.csv.gz`; 54,134 rows, 40 columns, 20,924 mutation IDs; all 12 months represented. Provenance/hash and initial quality findings recorded in `docs/dvf-yvelines-plan.md`.
- Implemented conservative extraction in `data/prepare_dvf.py`; six unit tests pass. 2025 review candidates: 4,062 sales (3,414 houses, 648 apartments); raw source hash unchanged. Multirow/multi-lot sales are excluded, creating material selection bias.
- Next: review candidate coverage and exceptional prices before earlier-year acquisition/training. Candidate file is not production-ready; no trained real-data model, API, frontend, or deployment. No Figma or Notion changes in this checkpoint.
- Follow-up review: 125 of 220 represented communes have fewer than 10 candidates. Potential recovery: 7,039 apartments and 1,115 houses in single-residential-row sales with dependencies; not added. Await user decision on estimating dwelling-plus-dependencies total before extending extraction. Unusual price/area ratios flagged diagnostically, not removed.
- Superseding decision and implementation: user approved dwelling-plus-dependencies transaction price. Extraction v2 produces 12,407 candidates (7,851 apartments, 4,556 houses), including 8,151 with recorded dependencies; nine tests pass. One residential row per complete transaction, only residential/dependency types, one consistent parcel/disposition/date/location/price with no missing component values; prices never summed. Multiple lots alone no longer exclude a sale.
- Current review file: `data/processed/dvf/2026-10-06/2025/bundled-v2/78_candidates.csv`; previous extraction preserved. `has_dependency` means a dependency row is recorded, not verified absence when false. Extreme-price review and earlier years remain pending; no training or deployment.
- V1 does not claim good-deal probability: transaction prices do not supply validated profitability labels. Preserve synthetic experiments separately.

## Previous checkpoint — Milestone 04, 2026-10-06

- Milestone 04 Numerical Data implementation reviewed and reproduced from a clean kernel.
- User reported completing Working with Numerical Data; notes read in Notion Data module: https://app.notion.com/p/3e99244020c6806ba7fed1ae2cf1d41a.
- Cleaned copy excludes one non-positive price: 399 rows; original CSV preserved. No missing values or exact duplicates.
- Split: 319 training / 80 test rows; training-only Z-score statistics reused for test and inference.
- Raw log loss: 0.257874929579486; scaled: 0.26966782270367917. Scaling did not improve test loss in this experiment.
- Scaled-model example: 72 m² / €220,000 → 31.024799086497% good-deal probability.
- Changing the dataset before re-splitting changes test membership; do not compare directly with Milestone 03 scores.
- Learning status: training-statistic reuse required explanation; independent conceptual mastery remains unverified.
- README: `milestones/04-numerical-data/README.md`. English Notion updated and re-fetched successfully with original notes preserved; implementation and documentation complete.
- Figma: no new user-facing flow and no production model replacement; no edit needed.
- Next: Working with Categorical Data, then Milestone 05 challenge. Translations optional; no commit authorized.
- Keep MLCC modules separate from engineering additions such as real-data acquisition, API/frontend, RAG, and AWS deployment.

## Previous checkpoint — 2026-09-25

- Milestone 03 Classification implementation is complete and clean-kernel results reproduced; see `milestones/03-classification/README.md`.
- Default-threshold counts: TN=64, FP=3, FN=2, TP=11. Accuracy=93.75%, precision≈78.57%, recall≈84.62%, F1≈81.48%, ROC-AUC≈0.961.
- Lowering the threshold to 30% produces TP=12 and FP=8: higher recall, lower precision. This is an educational comparison, not a validated threshold choice.
- Figma decision: no change needed for this evaluation-only milestone.
- Learning status: user completed the practical calculations; naming FP/FN required support. Threshold tradeoff was explained with actual results; do not claim independent mastery of every concept.
- English Classification Notion notes enriched and fetched again successfully; original course content preserved. Implementation and documentation are complete.
- Next learning step: Milestone 04 Numerical Data, full course module and exercises before implementation.
- Communication preference: concise Moroccan Darija, technical terms and code comments in English. On return, state current milestone and the immediate next step.
- Roadmap remains numerical/categorical data → generalization → real data → reusable inference/API/frontend → deployment, with neural networks, embeddings and LLM capabilities in the broader plan. V1/V2 separation was suggested, not formally approved.
- No commit authorized; translations remain optional.

## Status labels

- **Confirmed in conversation:** The user reported or showed this result during the project work.
- **Decided:** The direction was agreed, but implementation may not exist yet.
- **Discussed:** A possible future feature or architecture; not a commitment.
- **Verify in repository:** The conversation cannot prove the current filesystem state.

The repository is the source of truth. It was audited at `/Users/aminetabou/Work/real-estate-ai` on 2026-08-30. The audit was read-only; the user's uncommitted work was preserved.

## Repository audit snapshot

### Confirmed from repository

- Repository root: `/Users/aminetabou/Work/real-estate-ai`.
- Git branch: `master`.
- HEAD: `8acbf8c feat: add linear regression property price predictor`.
- `data/properties.csv` has 200 data rows plus its header and no missing values in `surface_m2` or `price`.
- `data/populate.py` deterministically generates the documented dataset and writes it beside the script.
- `notebooks/01-linear-regression.ipynb` contains the train/test split, model training, metrics, plot, and 72 m² prediction.
- `milestones/01-linear-regression/README.md` exists with the rounded Milestone 01 results and their interpretation.
- The clean verification reproduced all reported Milestone 01 values exactly.
- Installed versions in `.venv`: NumPy 2.2.6, Pandas 2.3.3, Matplotlib 3.10.9, and scikit-learn 1.7.2.

### Uncommitted state observed

- Modified: `notebooks/01-linear-regression.ipynb`.
- Untracked: `api/`, `milestones/`, and `requirements.txt`.
- These changes belong to the user and must not be discarded.

### Confirmed repository state after Milestone 01 cleanup

- Root `README.md` documents current status, setup, structure, workflow, and roadmap without claiming future features are implemented.
- `requirements.txt` pins the four verified runtime libraries used by Milestone 01.
- `.gitignore` covers the virtual environment, notebook checkpoints, Python bytecode/cache, and macOS metadata.
- `api/main.py` is empty; no API is implemented.
- `data/populate.csv` is an empty, apparently accidental file; do not delete it without user authorization.
- `src/`, `models/`, `tests/`, `web/`, and `infrastructure/` exist as empty target-architecture directories.
- The notebook is organized into explanatory cells, includes statistics, missing-value inspection, relationship exploration, training, evaluation, a sorted regression line, manual prediction, and interpretation.
- The milestone README documents data generation, split, MSE, least-squares behavior, limitations, and the user-facing capability.

## Project identity and goal

### Confirmed in conversation

- Working name: **Real Estate AI Intelligence Platform**; earlier wording included **Smart Real Estate Price & Investment Analyzer** and `real-estate-ai` / `real-estate-ml`.
- The user is an experienced React, Next.js, and TypeScript developer learning Python, ML, LLMs, and AI engineering through hands-on work.
- The project exists to turn each Google Machine Learning Crash Course (MLCC) module into a capability in one evolving portfolio application.
- The learning objective is as important as the product: the user must be able to explain each concept through code and results they produced.
- A second objective is preparation for an AWS AI certification, using AWS only when a service has a real architectural purpose.

### Decided

- Final product intent: estimate property values, identify potentially attractive listings, compare properties, and explain results in natural language.
- Build incrementally: local notebook experiments first, reusable Python code later, then a Python API, Next.js UI, and justified AWS deployment.
- Preserve one continuous repository and Git history rather than creating unrelated tutorial projects.

### Discussed target capabilities

- Property price prediction using regression.
- Deal probability and classification such as good deal, normal, or expensive.
- Numerical and categorical real-estate feature processing.
- Model comparison, including a neural-network model.
- Semantic search over property text using embeddings.
- Natural-language property analysis using an LLM and potentially RAG.
- Production training, inference, model versioning, deployment, monitoring, and responsible-AI analysis.

## Evolution of the project

1. The user wanted to move from frontend engineering toward AI engineering through practical coding rather than theory-only study.
2. Google MLCC was selected as the conceptual curriculum, with StatQuest used only when an explanation is needed.
3. A single real-estate project was chosen so each MLCC chapter adds a visible capability.
4. AWS certification preparation was added as an explicit objective.
5. A Figma North Star was created before development because the user prefers to establish foundations and see the target product.
6. Milestone 01 implemented a deliberately simple one-feature linear-regression experiment.
7. The workflow was expanded so every completed milestone ends with Figma, README, and Notion updates before the Git commit.

## Learning and milestone workflow

### Decided workflow

Current exception approved on 2026-10-06: pause the course and deliver the Yvelines V1 first. The learning workflow below resumes on user request; evaluation and leakage prevention still apply to product work.

`Learn complete MLCC module → receive project challenge → user implements → review/debug → verify conceptual understanding → update current-milestone Figma → create/update milestone README → finalize English Notion notes → optionally create Arabic and French Notion translations → Git commit → next module`

- Do not interrupt the course after every subsection; finish the full module and its exercises first.
- Do not immediately provide finished code. Start with requirements or a challenge, then hints, then direct assistance when blocked.
- Keep the learning method unchanged unless the user explicitly changes it.
- Each milestone must document real results and interpretations, not aspirational numbers.
- English milestone notes are the source of truth.
- After the English milestone page is finalized, optionally create complete Arabic and French translations as its child pages.
- The language profile is Arabic 10/10, French 8/10, and English 6/10; Arabic is the primary comprehension aid and French is secondary.
- Preserve code, formulas, metrics, API names, and identifiers unchanged in translations.
- The optional translation step must not block milestone completion.

### Planned MLCC-to-product roadmap

| Milestone | MLCC topic | Intended project capability | Status |
|---|---|---|---|
| 01 | Linear Regression | Predict price from `surface_m2` | Confirmed complete in conversation; verify repo |
| 02 | Logistic Regression | Deal probability | Repository, Figma, and English Notion verified complete |
| 03 | Classification | Deal class and classification metrics | Implemented and clean-kernel verified; see latest checkpoint |
| 04 | Numerical Data | Clean price, inspect distributions, scale surface/price | Implemented and clean-kernel verified; see latest checkpoint |
| 05 | Categorical Data | Location, property type, energy rating | In progress, paused for V1; saved implementation incomplete |
| 06 | Datasets, Generalization, Overfitting | Train/validation/test pipeline and regularization | Deferred for V1 |
| 07/08 | Neural Networks | Neural price model and comparison | Discussed; numbering varied in conversation |
| Later | Embeddings | Vector representation and semantic retrieval | Discussed |
| Later | LLMs | Natural-language property analysis | Discussed |
| Later | Production ML | AWS deployment, serving, monitoring | Discussed target |
| Later | AutoML | Compare an automated approach | Mentioned once; verify whether retained |
| Later | Fairness | Bias, limitations, responsible-AI analysis | Decided as a roadmap objective |

The exact current Google MLCC module names and ordering can change. Verify against the course before renumbering future milestones.

## Milestone 01: linear regression

### Goal

- Predict a property's price from surface area only.
- Make feature, label, weight, bias, prediction, error, training set, and test set concrete before adding complexity.

### Confirmed design and implementation details from conversation

- Feature: `surface_m2`.
- Label: `price`.
- Dataset: synthetic CSV with 200 rows.
- Surface generation: `np.random.randint(20, 150, 200)`.
- Price generation: `surface_m2 * 3500 + np.random.normal(0, 30000, 200)`.
- Reproducible data seed: `np.random.seed(42)`.
- Split: 80% training / 20% test, corresponding to 160 / 40 rows.
- Split reproducibility: `random_state=42`.
- Model: `sklearn.linear_model.LinearRegression`.
- Training call: `model.fit(X_train, y_train)`.
- Predictions were evaluated on `X_test`.
- Model parameters are available through `model.coef_[0]` and `model.intercept_`.
- Metrics: `mean_absolute_error`, `mean_squared_error`, and square-root MSE for RMSE.
- The test points and regression line were plotted; the X values must be sorted when drawing the line to avoid connecting randomly ordered test samples as a zigzag.
- A DataFrame with the `surface_m2` column should be used for manual prediction to avoid scikit-learn's feature-name warning.

### Known Milestone 01 results

| Result | Exact reported value | Rounded presentation |
|---|---:|---:|
| Weight / coefficient | `3605.14` (conversation also used a more precise value only indirectly) | `≈ €3,605/m²` |
| Bias / intercept | `-9306.26` | `≈ -€9,306` |
| MAE | `24615.57418833452` | `≈ €24,616` |
| MSE | `945544752.8349774` | `≈ 945,544,753 euros²` |
| RMSE | `30749.711426856957` | `≈ €30,750` |
| Prediction for 72 m² | `250264.04609195894` | `≈ €250,264` |

Verify the exact coefficient and intercept by rerunning the repository notebook or script. The rounded values above were reported in the conversation.

### Interpretation established with the user

- The approximate model equation is `predicted_price = 3605.14 × surface_m2 - 9306.26`.
- The weight means each additional square metre increases the predicted price by about €3,605.
- The generator's hidden rate was €3,500/m²; the fitted €3,605/m² value is close but not exact because the finite training sample contains random noise.
- The bias is the line's predicted price at 0 m². It defines the intercept but has no useful real-estate interpretation here.
- MAE means the average absolute difference across evaluated test predictions is about €24,616; it is not the error of one property.
- RMSE is higher because it penalizes larger errors more strongly. Its magnitude is consistent with the injected €30,000 noise.
- MSE is expressed in squared euros and is less intuitive for an end user.
- `LinearRegression.fit()` is real training, not guessing. Scikit-learn solves least squares using numerical linear algebra; this implementation does not expose the learning rate, epochs, or batch size used in MLCC's conceptual gradient-descent teaching.
- Residuals are the vertical distances between actual points and the regression line.
- The one-feature model omits important price factors such as location, condition, floor, rooms, property type, and energy rating.

### Milestone 01 completion claimed in conversation

- Linear regression model trained.
- Train/test split used.
- Weight and bias retrieved and interpreted.
- Test predictions produced.
- MAE, MSE, and RMSE calculated and interpreted.
- Regression visualization produced.
- Manual 72 m² prediction produced.
- User stated the milestone commit was done.
- Milestone Figma was updated.
- Linear-regression Notion notes were enriched with project results.

Repository items above were verified on 2026-08-30. Figma and Notion completion still require external verification.

## Milestone 02: logistic regression

### Verified repository implementation

- `data/populate_logistic.py` deterministically generates 400 synthetic rows.
- Model features are `surface_m2` and `listed_price`; the binary label is `good_deal`.
- The hidden `market_price` generates the teaching label but is excluded from the saved dataset and model inputs.
- The dataset contains 327 class `0` rows and 73 class `1` rows.
- The 80/20 split uses `random_state=42`, producing 320 training rows and 80 test rows.
- `LogisticRegression` produces class-1 probabilities with `predict_proba()` and final classes with `predict()`.
- Clean notebook execution reproduced a test log loss of `0.19474756502299875`.
- A 72 m² property listed at €220,000 produced a `39.31320156579382%` good-deal probability and class `0`.
- One negative synthetic `listed_price` is intentionally preserved for the Numerical Data milestone.

### Conceptual verification

- The user distinguished the internal score `z`, sigmoid probability, decision threshold, and predicted class.
- The user explained that probability is the model estimate and the threshold converts it into the final class.
- The user understood that log loss becomes larger for confident incorrect predictions.

### Verified Figma state

- The current-product frame `19:2` in the EstateAI Figma was updated and visually verified on 2026-09-10.
- The screen accepts surface and listed price and shows estimated value, good-deal probability, and a plain-language class result.
- A visible warning states that the prototype uses synthetic data and results can be wrong.
- Technical metrics, model names, weights, and infrastructure remain outside the end-user interface.

### Verified Notion state

- The English `Logistic regression` page was enriched and re-fetched successfully on 2026-09-10.
- The original MLCC notes were preserved and the verified EstateAI implementation, results, theory/library distinction, limitations, Figma outcome, and next milestone were appended.
- Arabic and French child-page translations remain an optional final learning aid and are not required to close the milestone.

## Architecture and project structure

### Early structure discussed for Milestone 01

```text
real-estate-ai/
├── data/
│   ├── properties.csv
│   └── populate.py
├── notebooks/
│   └── 01-linear-regression.ipynb
├── milestones/
│   └── 01-linear-regression/
│       └── README.md
├── .gitignore
├── README.md
└── requirements.txt
```

### Target structure discussed as the project matures

```text
real-estate-ai/
├── data/
│   ├── raw/
│   ├── processed/
│   ├── properties.csv
│   └── populate.py
├── notebooks/
│   ├── 01-linear-regression.ipynb
│   └── ...
├── src/
│   ├── preprocessing/
│   ├── training/
│   ├── evaluation/
│   └── inference/
├── models/
├── api/
│   └── main.py
├── web/
├── milestones/
│   └── NN-topic/
│       └── README.md
├── tests/
├── infrastructure/
│   └── aws/
├── .gitignore
├── README.md
└── requirements.txt
```

### Architectural rules

- Notebooks are for learning and experiments.
- Reusable preprocessing, training, evaluation, and inference code moves into `src/` only when needed.
- Saved trained artifacts belong in `models/` when model persistence is introduced.
- The Python backend is expected to expose model inference through FastAPI.
- The Next.js frontend communicates with Python through JSON over HTTP; it does not execute Python directly.
- Do not create empty Next.js or AWS infrastructure merely to resemble the target structure.
- The expected evolution is `notebook → reusable Python → saved model → FastAPI → Next.js → justified AWS infrastructure`.

## APIs and data flow

### Discussed local API contract, not confirmed implemented

- Development frontend: Next.js on `localhost:3000`.
- Development backend: FastAPI on `localhost:8000`.
- Request: `POST /predict` with JSON `{ "surface_m2": 72 }`.
- Input schema example: Pydantic `PropertyInput` with `surface_m2: float`.
- Response example: `{ "estimated_price": 250264.04609195894 }`.

### Target data flow

`Property form → Next.js → HTTP JSON request → FastAPI → preprocessing/inference code → trained model → JSON response → user-facing result`

Future GenAI flow was discussed as:

`Property data + model outputs + property text → embeddings/retrieval → LLM (potentially Bedrock) → natural-language explanation`

No API, frontend, model persistence mechanism, vector store, or RAG pipeline was confirmed as implemented.

## Dependencies, tools, and environment

### Milestone 01 dependencies discussed

- Python 3.11 or 3.12 was recommended, not verified.
- Jupyter notebooks inside VS Code.
- VS Code Python and Jupyter extensions.
- `numpy`.
- `pandas`.
- `matplotlib`.
- `scikit-learn`.
- `jupyter`.
- Git.
- Project-local `.venv` and `requirements.txt`.
- CSV as the initial data source; no database required.

### Future dependencies discussed but not selected or implemented

- FastAPI and Pydantic.
- Next.js, React, and TypeScript.
- TensorFlow/Keras or PyTorch for neural networks; no final choice was made.
- AWS CLI and AWS SDK/configuration when cloud work begins.
- A vector database or vector storage for RAG; no product was selected.
- Docker appeared in an early portfolio concept but was not established as a requirement.

Dependency versions were verified from the existing `.venv` and recorded in `requirements.txt`. The notebook kernel metadata reports Python 3.10.6; verify the active interpreter before changing that metadata.

## Figma and UI/UX rules

### Confirmed in conversation

- Figma file: [Dashboard](https://www.figma.com/design/O301uymGXWDrYe3VYRM6Rk/Dashbaord?node-id=1-2&m=dev).
- Final target node discussed: `1-2`.
- Milestone 01 node discussed: `19-2`.
- The final-target design is the stable North Star.
- A current-milestone screen evolves after each milestone to reflect only capabilities actually built.
- A Figma Auto Layout refinement failed atomically; the prior main design remained intact.

### Final-user UI rule

- Figma is for the final user, not the engineering team.
- Do not show MAE, MSE, RMSE, weights, bias, MLCC progress, model names, Bedrock, or AWS unless a technical concept becomes genuinely useful to the final user.
- Keep metrics and implementation details in notebooks, repository documentation, and engineering notes.
- Add a UI element only when a new ML capability creates user value.

### Milestone 01 UI

- Minimal flow: surface input → **Estimate value** → estimated property value.
- Reference example: `72 m² → €250,264`.

### Target user-facing concepts discussed

- Estimated value.
- Listed price.
- Potential saving or price difference.
- Opportunity score / deal probability.
- Similar properties.
- AI insight.
- Ask EstateAI.

The conversation contains earlier Figma versions that displayed MAE, MLCC progress, and AWS. Those were explicitly superseded by the final-user-only UI rule.

## README and Notion rules

### Milestone README

Create or update `milestones/NN-topic/README.md` at the end of each milestone. Include:

- Goal.
- Feature(s) and label(s).
- What was implemented.
- Concepts learned.
- Real metrics and results.
- Practical interpretation in the project domain.
- A real example prediction or output.
- What user-facing capability changed.
- Limitations and next step.

Do not copy illustrative future numbers into milestone documentation.

### Root README

- Present the project as an evolving end-to-end ML/GenAI application.
- Clearly separate current capabilities from the target roadmap.
- Do not claim unimplemented AWS, LLM, frontend, API, or neural-network features.

### Notion

- Linear Regression notes were reportedly updated at [this Notion page](https://app.notion.com/p/3ca9244020c680838ef1c9772a6fd89f).
- Certification objective was referenced through a separate Notion page; its exact certification name was not captured in the conversation and must be verified.
- At each milestone, preserve the original course concepts and enrich them with project examples, actual results, and the distinction between course theory and the repository's implementation.
- Notion updates are an external action and require access to the correct page/account.

## AWS and certification alignment

### Decided principles

- The project supports both MLCC learning and AWS AI certification preparation.
- Start locally; do not configure AWS before it solves a real need.
- Connect each relevant learning concept to an AWS equivalent when appropriate.
- Do not add services for decoration or portfolio keyword density.

### Discussed target service responsibilities

- Amazon S3: datasets and model artifacts.
- Amazon SageMaker: training, experimentation, or inference when production ML is reached.
- Amazon Bedrock: LLMs, embeddings, GenAI, potentially knowledge bases, RAG, guardrails, and evaluation.
- IAM: security and permissions.
- CloudWatch: logs, metrics, and monitoring.
- Other AWS services: only if the application requires them.

### Unknown

- Exact AWS certification name and current exam blueprint.
- AWS account, region, IAM strategy, budgets, credentials, and service access.
- Deployment topology, infrastructure-as-code tool, API hosting, frontend hosting, vector storage, and model-serving design.

These choices must remain open until the relevant milestone and must be validated against current AWS documentation and the user's certification target.

## Known bugs, limitations, and technical debt

### Encountered during Milestone 01

- A raw `.ipynb` file was edited like Python source; notebook files are JSON and should be created/opened through Jupyter tooling.
- `properties.csv` initially appeared empty because the generator wrote to a different relative path. The proposed fix was `Path(__file__).parent / "properties.csv"`.
- VS Code may show stale CSV contents until the file/explorer is refreshed.
- Predicting with `[[100]]` after training on a named DataFrame triggers a scikit-learn feature-name warning. Use a DataFrame with the `surface_m2` column.
- Training on the entire dataset was corrected to an 80/20 train/test split.
- Plotting an unsorted random test split can create a zigzag regression line; sort X for line rendering.

### Model limitations

- Synthetic data only.
- One input feature only.
- No real-world data cleaning or validation.
- No validation set or cross-validation confirmed.
- No uncertainty interval or calibration.
- Negative intercept has no practical meaning.
- Metrics reflect the controlled generator, not production real-estate performance.
- No model persistence, reusable pipeline, tests, API, frontend, cloud deployment, monitoring, fairness study, or security design confirmed.

## Rejected, postponed, or superseded items

- Postponed: real dataset until numerical and categorical data concepts are covered.
- Postponed: database; CSV is sufficient initially.
- Postponed: Next.js, FastAPI, AWS, vector database, and RAG until their engineering milestones.
- Rejected for current stage: building empty folders or infrastructure for appearance.
- Rejected learning style: generating the whole solution before the user attempts the challenge.
- Superseded: showing technical model metrics and infrastructure in the end-user Figma.
- Not established: TensorFlow/Keras versus PyTorch.
- Not established: Docker as a mandatory technology.

## Repository verification checklist

- Locate the actual repository root and confirm its canonical name.
- Inspect `git status`, recent commits, and whether the Milestone 01 commit exists.
- Inventory files and compare the real tree with the discussed structures.
- Verify `.gitignore` excludes `.venv`, notebook checkpoints, secrets, and generated artifacts as appropriate.
- Verify `requirements.txt` or other dependency metadata and Python version.
- Inspect `data/populate.py` and confirm deterministic generation and output path.
- Confirm `data/properties.csv` has 200 rows plus header and expected columns.
- Inspect and run `notebooks/01-linear-regression.ipynb` from a clean kernel.
- Reproduce the weight, bias, MAE, MSE, RMSE, plot, and 72 m² prediction.
- Verify data leakage is absent and evaluation uses only the test split.
- Confirm `milestones/01-linear-regression/README.md` exists and contains real results.
- Confirm root README accurately separates current and future scope.
- Check whether `src/`, `models/`, `api/`, `web/`, `tests/`, or `infrastructure/` already exist and whether any contain real code.
- Verify Figma and Notion state externally before claiming they are current.
