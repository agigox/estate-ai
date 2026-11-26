# RAG Document Assistant — Engineering Milestone

Verified on 2026-11-26. The RAG engineering milestone is closed. Implementation, evaluation and setup are documented. Watch the [85-second demo on YouTube](https://youtu.be/GeeIf2HMI60). The `06` matches the notebook, not completion of the paused MLCC generalization module.

[English Notion notes](https://app.notion.com/p/4249244020c6812881ebfb30a49d5f78) mirror the verified implementation and preserve the existing course notes.

## Goal and data

Answer property-document questions through Next.js with filename/page citations and explicit missing-information responses.

- Four fictional French property PDFs in `output/pdf/`: Versailles, Sartrouville, Poissy and Saint-Germain-en-Laye.
- Eight text-based pages; 31 chunks, up to 50 words each with 10-word overlap; chunks never cross pages.
- Inputs: a question and an explicitly selected filename. Output: answer and retrieved passages with one-based page numbers.
- No supervised features/label or model training in this milestone; reference answers are evaluation expectations.

## Implementation and concepts

`Next.js /documents → /api/documents/ask → FastAPI /documents/ask → retrieval → Ollama → answer + evidence`

1. `pypdf` extracts page text while preserving filename/page metadata.
2. Filter chunks to the selected file; rank by shared distinct words after removing common/property words.
3. Normalize `disponible`, `disponibles`, `disponibilité` and `disponibilités` to one search token; keep original source text unchanged.
4. Supply up to three positive matches as fresh context to local `qwen2.5:7b`, temperature 0, `num_predict=300`.
5. Ask for a factual sentence plus `[Source N]`; resolve that ID to exact retrieved filename/page. Reject unknown IDs or invented PDF filenames.
6. If retrieval is empty, return the missing-information message without calling the model. Otherwise the model can abstain when context is insufficient.

RAG retrieves external evidence before generating an answer; it does not require embeddings. The notebook explores semantic retrieval with multilingual MiniLM, but the reusable API uses keyword retrieval, not hybrid search or a vector database. These are engineering exercises alongside MLCC, not implementations of every course topic.

Citation resolution checks metadata, not whether every claim follows from the passage. An empty retrieval result does not prove that the full PDF lacks the answer. Temperature 0 does not guarantee identical results across model/runtime versions.

## Results and interpretation

| Evaluation | Correct answerable facts | Correct missing-information abstentions | Strict answer + citation passes |
|---|---:|---:|---:|
| Historical notebook | 14/15 | 5/5 | 17/20 |
| API before fixes | 14/15 | 5/5 | 18/20 |
| API after fixes | 15/15 | 5/5 | 20/20 |

Strict passing requires a correct factual answer with the exact filename and page, or an appropriate abstention without invented facts. All final requests returned HTTP 200. The final answers were manually reviewed against the PDFs and retrieved passages.

- [Final answers, evidence and review](../../docs/rag-api-evaluation-2026-11-26-fixed.json), including the evaluated source SHA-256.
- [Before fixes](../../docs/rag-api-evaluation-2026-11-26.json); intermediate attempts [1](../../docs/rag-api-evaluation-2026-11-26-attempt1.json) and [2](../../docs/rag-api-evaluation-2026-11-26-attempt2.json) retain the invented-filename and citation-only failures.
- 48 Python tests pass, covering source isolation, fresh context, chunking, availability matching, citation resolution and API errors.
- Previously verified frontend: 13 unit/contract tests, 11 browser checks, typecheck and build; these are integration checks, not answer-quality scores.

This is a reused, tuned development set of fictional documents. **20/20 is not a claim of general or production accuracy.** The notebook and API differ; their scores are historical checkpoints, not a controlled model comparison.

## Verified examples

- Versailles: “Combien de chambres possède l’appartement à Versailles ?” → 2 bedrooms, `01-versailles-appartement.pdf`, page 1.
- Saint-Germain: “Quand l’appartement à Saint-Germain-en-Laye sera-t-il disponible ?” → 15 December 2026, `04-saint-germain-appartement.pdf`, page 2.
- Sartrouville construction year → “Je ne trouve pas cette information dans les extraits fournis.”

## Run and verify

Requires Python 3.10, Node.js 22+, Ollama and the four sample PDFs. From the repository root:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
ollama pull qwen2.5:7b
```

Start Ollama only if its server is not already running:

```bash
ollama serve
```

In separate terminals, start the API and frontend:

```bash
LOKY_MAX_CPU_COUNT=2 .venv/bin/uvicorn api.main:app --host 127.0.0.1 --port 8000
```

```bash
cd web
npm ci
APP_ORIGIN=http://127.0.0.1:3003 ./node_modules/.bin/next dev --hostname 127.0.0.1 --port 3003
```

Open `http://127.0.0.1:3003/documents`. Use an available port and matching `APP_ORIGIN`; port 3001 belongs to another application in this workspace. Do not start duplicate servers. Model download needs internet; inference is local. The assistant works without the DVF artifact; the simulator needs its separate [artifact setup](../../docs/api-prototype-contract.md). `/health` checks that artifact, not Ollama readiness.

```bash
.venv/bin/python -m unittest discover -s tests
```

See the [API contract](../../docs/rag-api-contract.md) for curl examples, errors and timeouts, and [frontend instructions](../../web/README.md) for browser checks. Missing PDFs can be recreated with `output/pdf/generate_samples.py`, which requires ReportLab separately.

## User-facing change and limitations

- `/documents` provides file selection, question input, loading, cited answers, abstention and retry states.
- Shared North Star sidebar links home, simulator and assistant; mobile uses a modal menu. [Current Figma](https://www.figma.com/design/O301uymGXWDrYe3VYRM6Rk/Dashboard?node-id=73-169); North Star preserved.
- No upload, OCR, cross-document questions, conversation persistence, authentication or public deployment.
- Keyword retrieval still misses synonyms and inflections beyond the explicit availability aliases.
- PDFs are parsed per request. Prompt instructions and metadata validation do not guarantee semantic grounding or prompt-injection resistance.
- AWS is a later deployment/learning decision; no Bedrock, S3, IAM or certification coverage is claimed here.

## Milestone closure

- The learner explained the Versailles example. Ollama sees the selected passages. A passage about price cannot support a bedroom count, even if that detail appears elsewhere in the PDF.
- Demo complete: [85-second MP4](../../output/demo/estateai-rag-demo.mp4), silent with English captions; supported answer, filename/page evidence and missing-information case. The user approved a shorter recording. [Recording details](../../output/demo/README.md).
- Next, review the local interface and plan the AWS deployment and budget. Arabic and French translations of the notes are optional.
