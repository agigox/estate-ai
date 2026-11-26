# RAG notebook checkpoint — 2026-11-25

## Implemented

- Four fictional French PDFs, eight pages; 31 chunks of up to 50 words with 10-word overlap.
- Semantic-search learning baseline: multilingual MiniLM, 384 dimensions, maximum observed input 114 tokens against a 128-token limit.
- Selected answering path: explicit filename selection → exact-word keyword ranking within that file → up to three passages → local Ollama `qwen2.5:7b`.
- `ask_documents(question, selected_filename)` rebuilds context on every call, checks source isolation, and abstains without a model call when retrieval is empty.
- No leftover global `index` is used to overwrite a retrieved chunk. No automatic property routing or hybrid fusion is implemented.

## Run

1. Select the project `.venv` notebook kernel. Setup dependencies are listed in the first code cell; uncomment installation only for a new environment.
2. Start Ollama; run `ollama pull qwen2.5:7b` if the model is not already present.
3. Open `notebooks/06-rag-document-assistant.ipynb`, then Restart Kernel → Run All.
4. Review the 20 generated answers against the reference table. The final diagnostic cells describe historical experiments, not the selected answering path.

First-time embedding download needs internet. Generation uses `http://127.0.0.1:11434`; no external generation API is configured. Model/runtime versions can change results even with temperature 0.

## Verification

- Notebook executed through nbconvert in a fresh kernel, in order; verified outputs are saved in the notebook.
- Root unittest suite: 34 passed, including three regression checks for source isolation/fresh context, unknown files, and empty retrieval without generation.
- Manual evaluation: 14/15 answerable facts correct, 5/5 missing-information cases correctly declined.
- Strict answer-plus-filename/page score: **17/20**. Frozen answers: [evaluation JSON](rag-evaluation-2026-11-25.json).

| Question | Result | Remaining issue |
|---|---|---|
| 3: Versailles price | Correct amount | Missing citation |
| 6: Sartrouville garage | Correct fact | Source number instead of filename |
| 15: Saint-Germain availability | Abstention | Answer exists in document |

The former failures on bedrooms, price and DPE now contain correct facts. The earlier 17/20 semantic-only run and this 17/20 strict run have different failures and different scope: supplying a selected property is additional input, not a pure ranking improvement.

## Limits and handoff

- This small dataset was used for debugging/tuning; it is not an independent test or evidence of real-world accuracy.
- Exact words miss synonyms/inflections; empty retrieval does not prove a fact is absent from the full document.
- Filename selection must be explicit in the future UI. Do not silently infer that routing was solved, or support cross-property questions without further design.
- Prompt instructions do not guarantee correct citations. The next API design should carry retrieved source metadata separately from generated prose and expose abstention clearly.
- The notebook execution/wiring checkpoint is complete; retrieval quality remains limited and citation behavior is not production-validated. No more notebook experiments are required merely to claim a perfect score.
- Remaining milestone work: understanding check, reusable API, current-product Figma before Next.js, UI verification, milestone README/project docs/English Notion, optional AR/FR translations, two-minute recording. Commit only on user request; no deployment in this checkpoint.
