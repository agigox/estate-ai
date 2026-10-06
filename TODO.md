# TODO

## Current checkpoint — Product V1, Yvelines (78)

- [x] Agree priority: real data → API → frontend → deployment, for apartments and houses in Yvelines.
- [x] Review DVF source, licence, schema, and departmental download availability; see `docs/dvf-yvelines-plan.md`.
- [x] Download and profile a versioned 2025 department-78 snapshot; record provenance/checksum and exclude raw/processed data from Git.
- [ ] Acquire earlier years after verifying source links and coverage; preserve synthetic datasets.
- [ ] Audit transaction groups, coverage, missing fields, and exclusions before finalizing cleaning rules.
- [x] Implement/test conservative single-row, single-or-no-lot extraction; reproduce 4,062 review candidates and additive exclusion counts.
- [ ] Review exceptional prices and selection bias (only 648 apartments retained); do not treat candidates as a finalized training set.
- [ ] Train and evaluate sale-price baselines with chronological validation/test and no transaction leakage.
- [ ] Package preprocessing/model, add tests, then expose a documented FastAPI prediction endpoint.
- [ ] Build the Next.js estimation flow against the verified API; update current-product Figma when inputs/results are established.
- [ ] Agree hosting, cost, security, and teardown before deploying; verify an end-to-end prediction.
- Milestone 05: in progress, paused; saved notebook contains only the toy DataFrame, later outputs are conversation-only.
- Milestones 06–12: deferred (Generalization, Neural Networks, Embeddings, LLMs, Production ML, AutoML, Fairness).
- Resume unfinished learning work when the user says “on reprend les milestones”. No commit authorized.

## Previous checkpoint — Milestone 04

- [x] Review numerical-data notes and complete the guided implementation.
- [x] Verify cleaned rows, missing values, duplicates, histograms, train/test split, and training-only scaling.
- [x] Reproduce raw/scaled log loss and new-property prediction from a clean kernel.
- [x] Create Milestone 04 README and record limitations and the no-change Figma decision.
- [x] Synchronize and verify English Data module Notion notes.
- [ ] Optional Arabic/French translations; commit only on request.
- [ ] Deferred: finish Milestone 05 and its learning checks after product V1, on user request.
- Learning follow-up: revisit training-statistic reuse through practice; explanation given, independent mastery not claimed.

## Previous checkpoint — Milestone 03

- [x] Complete user-led binary classification evaluation in an independent notebook.
- [x] Reproduce confusion matrix, precision, recall, F1, baseline, ROC-AUC, prediction bias, and the 30% threshold experiment from a clean kernel.
- [x] Correct copied comments and create `milestones/03-classification/README.md`.
- [x] Review the threshold tradeoff through the project's actual results.
- [x] Record that no Figma change is needed for this evaluation-only milestone.
- [x] Enrich and verify English Classification Notion notes, preserving original course content.
- [ ] Optional Arabic/French translations.
- [ ] Commit only when requested.
- [x] Continue to MLCC Numerical Data and the Milestone 04 challenge.

## Priority 0: establish repository truth

- [x] Locate and open the actual repository root: `/Users/aminetabou/Work/real-estate-ai`.
- [x] Inspect the real file tree and reconcile it with `PROJECT_CONTEXT.md`.
- [x] Inspect Git status and recent history; verify commit `8acbf8c`.
- [x] Record the verified dependencies and existing notebook kernel version.
- [x] Expand `.gitignore` for `.venv`, notebook checkpoints, Python caches, and macOS metadata.
- [x] Record verified repository state in `PROJECT_CONTEXT.md` without deleting historical context.

## Priority 1: verify Milestone 01

- [x] Inspect `data/populate.py`; deterministic generation and script-relative CSV output are confirmed.
- [x] Confirm `data/properties.csv` contains 200 data rows with `surface_m2` and `price`.
- [x] Reproduce the notebook's training/evaluation logic cleanly in the project environment.
- [x] Refactor the notebook into ordered explanatory cells and execute all code in sequence.
- [x] Add missing-value checks, exploratory statistics, and the initial scatter plot.
- [x] Confirm 80/20 split with `random_state=42` and no data leakage in the current simple flow.
- [x] Confirm training uses `LinearRegression.fit(X_train, y_train)`.
- [x] Reproduce coefficient, intercept, test predictions, MAE, MSE, and RMSE exactly.
- [x] Reproduce the 72 m² prediction using a DataFrame with the correct feature name.
- [x] Sort X before drawing the regression line.
- [x] Compare reproduced results with the conversational values below; all match exactly.

Expected values to verify:

- Weight: `≈ 3605.14`.
- Bias: `≈ -9306.26`.
- MAE: `24615.57418833452`.
- MSE: `945544752.8349774`.
- RMSE: `30749.711426856957`.
- 72 m² prediction: `250264.04609195894`.

## Priority 2: close Milestone 01 documentation

- [x] Confirm `milestones/01-linear-regression/README.md` exists.
- [x] Document the goal, feature, label, generator, split, model, metrics, interpretations, example prediction, and limitations.
- [x] Explain that scikit-learn's `LinearRegression` uses least-squares numerical linear algebra rather than an exposed gradient-descent loop.
- [x] State clearly that results come from controlled synthetic data and do not represent production property accuracy.
- [x] Update the root README to distinguish implemented Milestone 01 from the future product roadmap.
- [x] Populate `requirements.txt` with verified reproducible dependencies.
- [x] Expand `.gitignore` for notebook and Python-generated artifacts.
- [ ] Decide whether the empty `data/populate.csv` should be removed; it was not deleted during the audit.
- [ ] Verify the current-milestone Figma contains only the end-user flow `surface → estimate → estimated value`.
- [ ] Verify the final-target Figma remains the stable North Star.
- [ ] Verify the Linear Regression Notion page contains the actual project results and theory/implementation distinction.
- [ ] Complete any missing Figma or Notion step only with valid access and explicit evidence.

## Priority 3: close Milestone 02

- [x] Confirm the user completed the full Google MLCC Logistic Regression module and exercises.
- [x] Define the deal-probability target without exposing the hidden `market_price` to the model.
- [x] Generate a reproducible synthetic `good_deal` label for the learning milestone.
- [x] Complete the user-led notebook implementation and beginner-oriented code comments.
- [x] Evaluate predicted probabilities and explain their property-domain meaning.
- [x] Reproduce the notebook cleanly with a test log loss of `0.19474756502299875`.
- [x] Verify the user's understanding of `z`, sigmoid, probability, threshold, class, and log loss.
- [x] Update and visually verify the current-milestone Figma with deal probability and a synthetic-data warning.
- [x] Create `milestones/02-logistic-regression/README.md` with reproduced results.
- [x] Update and verify the corresponding English Notion notes without replacing the original course content.
- [ ] Optionally create complete Arabic and French child-page translations after the English Notion page is final.
- [ ] Commit only when requested after the milestone is verified.

## Subsequent milestone backlog

- [x] Classification: evaluate binary deal predictions, confusion matrix, precision, recall, F1, ROC-AUC, baseline, and prediction bias.
- [ ] Numerical data: add and clean price, surface, rooms, bedrooms, outliers, scaling, and transformations only as taught.
- [ ] Categorical data: add location, property type, and energy rating with an explicit encoding strategy.
- [ ] Datasets/generalization: introduce train/validation/test discipline, cross-validation where useful, and leakage checks.
- [ ] Overfitting: compare train/validation behavior and introduce justified regularization or complexity control.
- [ ] Real dataset: active V1 priority; follow the DVF Yvelines acquisition plan above.
- [ ] Reusable ML code: extract stable preprocessing, training, evaluation, and inference from notebooks into `src/`.
- [ ] Tests: cover deterministic data generation, preprocessing, prediction shape/schema, and evaluation logic.
- [ ] Model persistence: choose an artifact format and versioning approach when inference leaves the notebook.
- [ ] FastAPI: define and implement a validated `/predict` contract using reusable inference code.
- [ ] Next.js: build the end-user analysis flow only after the API contract is stable.
- [ ] Neural networks: choose TensorFlow/Keras or PyTorch based on the learning milestone and compare against simpler baselines.
- [ ] Embeddings: define a concrete semantic-search use case and evaluation method before selecting storage.
- [ ] LLM/RAG: define grounded prompts, citations/context rules, evaluation, safety, and cost controls.
- [ ] Fairness: identify sensitive/proxy variables, limitations, intended use, and measurable bias checks.
- [ ] Production ML: add model/data versioning, deployment, observability, rollback, and operational documentation.

## AWS and certification decisions pending

- [ ] Identify the exact AWS certification from the user's Notion page.
- [ ] Compare the current exam blueprint with project milestones.
- [ ] Define AWS budget, account/region constraints, permissions, and teardown policy before provisioning.
- [ ] Introduce S3 only when cloud dataset or artifact storage is needed.
- [ ] Evaluate SageMaker only when managed training or serving has clear learning/product value.
- [ ] Introduce Bedrock only for a defined LLM, embedding, RAG, guardrail, or evaluation use case.
- [ ] Add least-privilege IAM and CloudWatch monitoring with the first deployed workload.
- [ ] Select infrastructure-as-code and hosting topology only when deployment requirements exist.
- [ ] Never commit credentials, keys, secrets, account identifiers, or sensitive state.

## Open decisions

- [ ] Canonical repository name: `real-estate-ai`, `real-estate-ml`, or another existing name.
- [ ] Exact current directory structure and whether suggested folders were created.
- [ ] Whether the root README and milestone README already exist and match current results.
- [ ] Whether the dataset and notebook are committed or generated locally.
- [x] V1 geography and source: Yvelines (78), apartments/houses, DVF under Licence Ouverte 2.0; acquisition and cleaning pending.
- [ ] Definition of a “good deal” and how labels avoid circular logic.
- [ ] TensorFlow/Keras versus PyTorch.
- [ ] Model artifact format and versioning method.
- [ ] API hosting and frontend hosting.
- [ ] Vector storage and retrieval approach.
- [ ] LLM provider/model and whether Bedrock is mandatory for the final implementation.
- [ ] Authentication, persistence, user history, and privacy requirements.
- [ ] Current Figma and Notion state after the last conversation update.

## Explicitly postponed

- [ ] Database until persistence requirements exist.
- [ ] Next.js application until inference is reusable and the API contract is ready.
- [ ] AWS configuration until a milestone needs cloud infrastructure.
- [ ] Vector database and RAG until embeddings/LLM milestones.
- [ ] Empty folders or speculative abstractions created only to resemble the target architecture.
