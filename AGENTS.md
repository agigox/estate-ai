# AGENTS.md

## Scope and source of truth

- Treat the repository as the source of truth; `PROJECT_CONTEXT.md` records conversation history, not guaranteed current state.
- Before editing, inspect the repository tree, Git status, dependency files, notebooks, tests, and relevant documentation.
- Label conclusions as implemented, decided, discussed, or unknown when evidence is incomplete.
- Do not claim an external Figma, Notion, AWS, or deployment change without verifying it.

## Required working method

- Always present a short plan for user review before starting work.
- State assumptions explicitly and ask one clarifying question at a time only when repository evidence cannot resolve ambiguity safely.
- Define verifiable success criteria for every change.
- Make the smallest change that satisfies the current milestone.
- Preserve unrelated code and user changes.
- Match existing repository conventions.
- Verify proportionally with notebook execution, tests, linting, type checks, or focused manual checks.
- Give direct feedback without hedging.
- Use concise bullets for summaries.
- Do not commit unless the user explicitly asks.

## Learning-first rule

- This is both a product and a guided AI-learning project.
- Do not immediately hand the user a complete milestone solution when the intended workflow is a learning challenge.
- Preferred sequence: requirements → user attempt → review → focused hint → direct fix only when requested or blocked.
- Ask the user to explain core concepts in project terms before closing a learning milestone.
- Distinguish MLCC theory from the actual library implementation. Example: MLCC teaches gradient descent, while `sklearn.linear_model.LinearRegression` solves least squares without user-configured learning rate, epochs, or batch size.

## Milestone workflow

For every completed milestone:

1. Verify the implementation and reproduce its results.
2. Verify the user understands the key concepts and practical meaning.
3. Update only the current-milestone Figma with user-facing value.
4. Create or update `milestones/NN-topic/README.md` with actual results.
5. Update the related English Notion notes with project examples and theory/implementation distinctions.
6. As an optional final learning step, create complete Arabic and French translations as child pages of the English milestone page.
7. Keep English as the source of truth; preserve code, formulas, metrics, API names, and identifiers unchanged in translations.
8. Use Arabic as the primary comprehension aid and French as the secondary comprehension aid.
9. Commit only after the user requests it or follows the agreed Git step.
10. Start the next MLCC module only after the current milestone is closed.

Language profile for milestone translations:

- Arabic: 10/10.
- French: 8/10.
- English: 6/10.
- Create translations only after the English milestone content is finalized; this optional step must not block milestone completion.

If Figma or Notion access is unavailable, complete repository work and report the external step as pending; do not fabricate completion.

## Architecture rules

- Keep experiments and explanatory work in `notebooks/`.
- Move code into `src/` only when it is genuinely reusable or needed by training/inference outside a notebook.
- Keep preprocessing, training, evaluation, and inference responsibilities separate when those modules exist.
- Do not create speculative abstractions, empty application shells, or unused AWS infrastructure.
- Preserve the intended evolution: notebook → reusable Python → model artifact → FastAPI → Next.js → AWS.
- Frontend and Python backend communicate through a documented HTTP/JSON API.
- Never run Python directly from the browser/frontend.
- Introduce a database only when persistence/query requirements justify it; CSV is the initial data source.

## Current Milestone 01 invariants

Until the repository proves otherwise, preserve and verify:

- Feature column: `surface_m2`.
- Label column: `price`.
- Synthetic dataset: 200 rows.
- Generator: integer surfaces from 20 through 149 and `price = surface_m2 * 3500 + Gaussian noise`.
- Noise standard deviation: €30,000.
- Random seed: 42.
- Train/test split: 80/20 with `random_state=42`.
- Model: scikit-learn `LinearRegression`.
- Prediction inputs should retain the `surface_m2` feature name.
- Test-set evaluation: MAE, MSE, RMSE.
- Regression line rendering must sort X before connecting predictions.

Expected conversational results to reproduce, not hardcode:

- Weight: approximately `3605.14`.
- Bias: approximately `-9306.26`.
- MAE: `24615.57418833452`.
- MSE: `945544752.8349774`.
- RMSE: `30749.711426856957`.
- 72 m² prediction: `250264.04609195894`.

If rerun results differ, investigate dependency versions, random generation, row ordering, split inputs, and notebook state. Update documentation to verified results rather than forcing old values.

## UI and Figma rules

- The final-target Figma is the stable North Star; the current-milestone screen evolves.
- Figma is for end users.
- Do not expose MAE, MSE, RMSE, weight, bias, model names, MLCC progress, Bedrock, or AWS unless the user has a direct need for that information.
- Keep technical learning details in notebooks, README files, and engineering notes.
- Add UI only when a completed capability creates user value.
- Milestone 01 UI should remain minimal: surface input → estimate action → estimated value.
- Do not present future mockups as implemented functionality.

## Documentation rules

- Use one README per milestone under `milestones/NN-topic/README.md`.
- Include goal, data, features/labels, implementation, metrics, interpretation, example, limitations, user-facing change, and next step.
- Use actual reproduced values; explicitly mark illustrative examples.
- Root README must separate current implementation from target roadmap.
- Keep Notion's original course concepts and enrich them with repository examples.
- Record whether a statement is repository-verified or inherited from conversation context.

## AWS and certification rules

- AWS supports the certification objective and production architecture; it is not decoration.
- Do not configure or provision AWS until the relevant milestone and user authorization.
- Use S3 for datasets/artifacts only when cloud storage is needed.
- Use SageMaker only when managed training, experimentation, or serving is justified.
- Use Bedrock only when LLM, embedding, RAG, guardrail, or evaluation needs exist.
- Use IAM least privilege and CloudWatch for appropriate monitoring when AWS is introduced.
- Verify the exact certification and current exam blueprint before aligning tasks.
- Never commit credentials, secrets, account identifiers, `.env` files, keys, or generated cloud state containing sensitive values.
- Cost, region, quotas, service access, and teardown must be planned before provisioning.

## Code and data quality

- Prefer simple, explicit Python suitable for learning.
- Keep feature shapes and column names visible; explain why scikit-learn expects 2D feature input.
- Avoid notebook hidden-state dependencies; verify from a clean kernel in top-to-bottom order.
- Use deterministic seeds where reproducibility is part of the lesson.
- Prevent train/test leakage.
- Keep generated data reproducible rather than manually editing CSV rows.
- Use paths based on the script location for generated files.
- Add tests when logic moves from notebooks into reusable modules.
- Do not treat synthetic-data metrics as evidence of real-world accuracy.

## Constraints

- Do not replace the incremental course-driven workflow with a large rewrite.
- Do not add features beyond the current milestone.
- Do not silently change dataset semantics, seeds, split rules, or metric definitions.
- Do not add a real dataset before the relevant data-processing milestone without explicit agreement.
- Do not select TensorFlow/Keras versus PyTorch, a vector database, hosting service, or infrastructure-as-code tool without current requirements.
- Do not expose internal model metrics in the final-user interface by default.
- Do not invent missing repository state, AWS setup, Figma changes, Notion changes, or completed milestones.

## Before closing any task

- Show that the requested behavior works.
- List only material changed files and focused verification results when a summary is requested.
- Identify unresolved repository unknowns directly.
- Update `PROJECT_CONTEXT.md` and `TODO.md` if the project's confirmed state or decisions changed materially.
