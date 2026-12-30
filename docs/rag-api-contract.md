# Document assistant API — local prototype

Current checkpoint: [30 November local evidence](local-evaluation.md) includes both implemented browser paths, 48 Python tests, 12 browser tests and a new 7/8 reserve-question result. Historical handoff items at the end of this page describe the 26 November stage; they are not the current completion checklist.

Implemented and reviewed on 2026-11-26. This API answers questions about four fictional property PDFs. The Figma-based [Next.js frontend](../web/README.md) now serves `/documents` through its same-origin proxy. It does not estimate prices or modify the existing DVF simulator logic.

## Run locally

From the repository root, with Python 3.10 and Ollama installed:

```bash
.venv/bin/python -m pip install -r requirements.txt
ollama pull qwen2.5:7b
# In a separate terminal, only if the Ollama application/server is not running:
ollama serve
# Start the API in another terminal:
LOKY_MAX_CPU_COUNT=2 .venv/bin/uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Ollama must listen on `http://127.0.0.1:11434`; the Python client uses a 120-second timeout and model `qwen2.5:7b`. Model download requires network access; generation runs locally. PDFs are read from `output/pdf/`, resolved relative to `src/rag.py`, not the terminal directory. If samples are absent, their authoring script is `output/pdf/generate_samples.py` (requires ReportLab separately).

Open `http://127.0.0.1:8000/docs` for the interactive schema. `GET /health` checks only the DVF model artifact: it is **not an Ollama or document readiness check**. RAG can work without the DVF artifact. See [prediction API setup and contract](api-prototype-contract.md) for `/predict`.

## POST /documents/ask

```bash
curl -sS http://127.0.0.1:8000/documents/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"Combien de chambres possède l’appartement à Versailles ?","filename":"01-versailles-appartement.pdf"}'
```

| Field | Required validation |
|---|---|
| `question` | String, 1–1000 characters, at least one non-whitespace character |
| `filename` | String, 1–200 characters, exact catalog filename |

Both fields are required; extra fields and incorrect types are rejected. The caller explicitly selects one document. No automatic property routing or file upload is implemented.

| Filename | Property |
|---|---|
| `01-versailles-appartement.pdf` | Appartement à Versailles |
| `02-sartrouville-maison.pdf` | Maison à Sartrouville |
| `03-poissy-studio.pdf` | Studio à Poissy |
| `04-saint-germain-appartement.pdf` | Appartement à Saint-Germain-en-Laye |

Illustrative successful response (answer wording varies; passage shortened here):

```json
{
  "answer": "L’appartement comprend 2 chambres (01-versailles-appartement.pdf, page 1).",
  "retrieved_passages": [
    {
      "filename": "01-versailles-appartement.pdf",
      "page": 1,
      "text": "Il comprend 3 pièces principales, dont 2 chambres."
    }
  ]
}
```

`retrieved_passages` contains up to three original chunks supplied as evidence, with one-based PDF page numbers. These are **not automatically verified citations for every generated claim**. The prompt requests a factual sentence plus `[Source N]`. The code expands that ID using the exact filename/page of the referenced retrieved passage. Unknown IDs or generated PDF filenames outside the evidence are rejected through the existing 503 boundary. This verifies reference metadata, not whether every claim is supported. Document text remains data, not instructions.

Missing information is a normal **200** response with `answer` set to `Je ne trouve pas cette information dans les extraits fournis.` The model may append an explanation. If retrieval finds no matches, this exact message and an empty passage list are returned without calling Ollama. An abstention can also contain passages when retrieved text lacks the answer.

## Errors

All documented errors have the shape `{"detail":{"code":"..."}}`.

| HTTP | Code | Meaning / client behavior |
|---|---|---|
| 422 | `invalid_input` | Invalid JSON/body/fields; correct the request |
| 422 | `unknown_document` | Filename outside the catalog; select a listed file |
| 503 | `document_unavailable` | Loading succeeded but selected PDF has no usable chunks; check sample files |
| 503 | `document_assistant_unavailable` | PDF loading failed, Ollama failed/timed out, or result schema is invalid; check backend and retry |

If the PDF folder is entirely empty, loading itself fails and returns `document_assistant_unavailable`. Internal exception messages and paths are not returned. The request is synchronous; no streaming, conversation history, pagination, authentication, or rate limiting is implemented. Bind to loopback only; this is not a public deployment contract.

## Retrieval and limits

1. Read PDF pages and create chunks of up to 50 words with 10 words of overlap, preserving filename/page.
2. Filter to the selected filename; remove common words and the property name from the question. Normalize `disponible`, `disponibles`, `disponibilité` and `disponibilités` to the same search token in both questions and passages; preserve original PDF text.
3. Rank by shared distinct words, keep up to three positive matches (ties preserve chunk order).
4. Build fresh context per request; ask local Ollama with temperature 0 and `num_predict=300`.

This reusable API uses **keyword retrieval**, not embeddings, hybrid search, or a vector database. Synonyms, inflections and unsupported facts can produce missed answers. Citation instructions do not guarantee grounded output. All PDFs are parsed on each request; a corrupt PDF can fail loading even when another property is selected. There is no OCR for scanned files or ingestion cache.

## Verification and handoff

- Automated: `.venv/bin/python -m unittest discover -s tests` — 48 tests pass, including availability matching, source-ID expansion and rejection of invented references. Tests cover chunk overlap, source isolation, fresh context, no-evidence abstention, request validation, unknown/missing files, backend failure and invalid response handling. Ollama is mocked, so these tests do not measure generation quality.
- Real sample extraction: four PDFs, eight pages, 31 chunks; Versailles bedroom evidence retrieved with filename/page.
- User-reported Swagger smoke checks: answer with source 200; unknown file 422; blank question 422; missing information 200; unreachable Ollama 503 then restored 200; `/predict` still returns 200 with both dependency scenarios.
- Historical notebook evaluation: [frozen results](rag-evaluation-2026-11-25.json), 14/15 factual answers, 5/5 missing-information abstentions, 17/20 strict including citations. These are not a fresh score for the reusable API, whose prompt additionally rejects a bare `Source 1` citation.
- Live API evaluation on 2026-11-26: [answers and evidence](rag-api-evaluation-2026-11-26.json); 14/15 correct facts, 5/5 missing-information abstentions, 18/20 strict passes. Q10 omits the filename in its generated citation; Q15 retrieves no passage because `disponible` does not match `disponibilité`. All requests returned HTTP 200. The reused development set does not establish general accuracy.
- After fixes: [final live API evaluation](rag-api-evaluation-2026-11-26-fixed.json) passes 20/20 strict: 15/15 supported answers with filename/page citations and 5/5 abstentions. Two intermediate 19/20 attempts are retained as `rag-api-evaluation-2026-11-26-attempt1.json` (invented filename) and `rag-api-evaluation-2026-11-26-attempt2.json` (citation-only answer). This is still a tuned development set, not independent accuracy evidence.
- Figma and Next.js integration are implemented. Next: milestone README/English Notion, understanding check and a two-minute demo recording. No full milestone completion or deployment claimed.
