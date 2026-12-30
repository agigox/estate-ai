# Real Estate AI Intelligence Platform

An incremental AI-learning project that turns each Google Machine Learning Crash Course module into a working real-estate capability.

## Current status

**Local verification, 30 November 2026:** both the document assistant and DVF simulator are implemented. Start with the [current evidence and limitations](docs/local-evaluation.md), [two-minute demo and commands](output/demo/README.md), and [French portfolio/interview sheet](docs/portfolio-fr.md). This iteration reproduced the DVF holdout metrics and passed 48 Python, 13 web and 12 browser tests. Eight new RAG questions yielded seven reviewed passes and one retrieval failure; this is not general accuracy. Older milestone sections below retain their historical context.

The [local document assistant API](docs/rag-api-contract.md) and [Next.js `/documents` interface](web/README.md) answer questions about four fictional property PDFs using selected-document keyword retrieval and local Ollama. The Figma-based interface returns filename/page evidence and handles missing information and backend errors. The [RAG engineering milestone](milestones/06-rag-document-assistant/README.md) documents setup and the final live evaluation: 20/20 strict passes on the tuned development questions, not general accuracy. An [85-second captioned demo on YouTube](https://youtu.be/GeeIf2HMI60) is public ([MP4](output/demo/estateai-rag-demo.mp4)). The learner completed the final understanding check and the RAG milestone is closed.

A [local experimental FastAPI prototype](docs/api-prototype-contract.md) serves two labeled DVF dependency scenarios with strict input/support checks. The [Next.js frontend](web/README.md) now calls it through a same-origin proxy and has been tested with the real artifact on desktop and mobile. The model artifact is built locally and excluded from Git. Public deployment remains pending.

The [V1 release guide](docs/v1-release.md) records the local acceptance results, the AWS hosting estimates, and the steps to verify a public release.

Product V1 now targets sale-price estimation in Yvelines (78); the MLCC learning track is paused. DVF 2022–2025 candidate data and chronological cohorts are prepared. [First real-data median baselines](docs/dvf-baseline.md) are evaluated on 2024; the best reference has MAE approximately €107,039, not production-ready accuracy. The local API and frontend remain experimental.

The [first feature-based regression experiment](docs/dvf-regression.md) reduces full-2024 validation MAE to approximately €69,807. Frozen evaluation on all 12,407 selected 2025 sales gives MAE approximately €67,989; serving readiness remains pending and unresolved transaction-quality limitations prevent production accuracy claims.

Milestones 01–04 are implemented as independent learning notebooks:

- [01 — Linear Regression](milestones/01-linear-regression/README.md): estimate price from surface.
- [02 — Logistic Regression](milestones/02-logistic-regression/README.md): estimate good-deal probability.
- [03 — Classification](milestones/03-classification/README.md): evaluate class decisions, thresholds, and probability ranking.
- [04 — Numerical Data](milestones/04-numerical-data/README.md): clean invalid prices and compare raw versus scaled features.

Milestone 01 results:

- Dataset: 200 synthetic properties
- Feature: `surface_m2`
- Label: `price`
- Model: scikit-learn `LinearRegression`
- Train/test split: 80/20 with `random_state=42`
- MAE: approximately €24,616
- RMSE: approximately €30,750
- Example: 72 m² → approximately €250,264

These results describe a controlled learning dataset, not real-world market accuracy.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Open `notebooks/01-linear-regression.ipynb` in VS Code or Jupyter and select the `.venv` kernel.

## Repository structure

```text
data/           Synthetic dataset and generator
notebooks/      Learning experiments
milestones/     Results and lessons from each milestone
src/            Reusable ML code when needed
models/         Saved model artifacts when introduced
api/            Local experimental FastAPI service
web/            Local Next.js simulation frontend and browser tests
tests/          Tests for extracted code
infrastructure/ Future AWS infrastructure
```

Learning experiments remain in notebooks; the local prediction API and frontend are implemented. See [frontend setup](web/README.md) to run the complete flow. Deployment remains future work.

## Learning workflow

`MLCC module → project milestone → review → Figma → milestone README → Notion → Git commit`

See [`PROJECT_CONTEXT.md`](PROJECT_CONTEXT.md) for confirmed history and architecture, and [`TODO.md`](TODO.md) for the verified backlog.

## Roadmap

- Numerical and categorical data: richer property features
- Generalization and overfitting: stronger evaluation
- Neural networks: model comparison
- Embeddings and LLMs: semantic retrieval and property explanations
- Production ML: justified AWS deployment and monitoring
