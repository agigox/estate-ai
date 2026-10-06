# Real Estate AI Intelligence Platform

An incremental AI-learning project that turns each Google Machine Learning Crash Course module into a working real-estate capability.

## Current status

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
api/            Future Python API
web/            Future Next.js application
tests/          Tests for extracted code
infrastructure/ Future AWS infrastructure
```

The implemented capabilities run in notebooks; API, frontend, and deployment remain future work.

## Learning workflow

`MLCC module → project milestone → review → Figma → milestone README → Notion → Git commit`

See [`PROJECT_CONTEXT.md`](PROJECT_CONTEXT.md) for confirmed history and architecture, and [`TODO.md`](TODO.md) for the verified backlog.

## Roadmap

- Numerical and categorical data: richer property features
- Generalization and overfitting: stronger evaluation
- Neural networks: model comparison
- Embeddings and LLMs: semantic retrieval and property explanations
- Production ML: justified AWS deployment and monitoring
