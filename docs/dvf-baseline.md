# DVF baseline 01 — validation reference

Verified 2026-10-06. Experiment only; no API or deployed model.

## Reproduce

```bash
.venv/bin/python notebooks/dvf_baseline.py
.venv/bin/python -W error::FutureWarning -m unittest discover -s tests -v
```

- Fit on all 27,894 candidates from 2022–2023; evaluate all 10,323 candidates from 2024 without exclusions/clipping.
- Frozen input hashes are checked against the split manifest; no `holdout.csv` read or 2025 prediction in this experiment.
- Full local metrics: `data/processed/dvf/2026-10-06/baseline-v1/validation_metrics.json` (ignored by Git).

## Baselines and actual results

| Predictor | Validation MAE | Median absolute error | 90th-percentile absolute error |
|---|---:|---:|---:|
| Global training-price median | €152,758.12 | €103,400.00 | €322,000.00 |
| Training median by property type | €138,267.69 | €89,000.00 | €290,780.00 |
| Training median by commune and type | €107,038.79 | €65,875.00 | €239,000.00 |

- Learned global median: €278,000; apartment median: €227,000; house median: €395,000.
- Local median requires at least 20 training sales, chosen before validation evaluation. For 536 validation rows, fall back to type median; an unseen type would fall back to global median.
- Local baseline, apartments: 6,674 sales, MAE €93,971.82, median error €58,266.00.
- Local baseline, houses: 3,649 sales, MAE €130,938.21, median error €84,250.00.
- Local baseline, 59 flagged sales: MAE €386,852.47; remaining 10,264: MAE €105,430.35. Flagged/unflagged subsets are diagnostics only; the headline score includes both.

## Interpretation and limits

- A baseline is a deliberately simple reference to beat, not evidence of launch readiness. These baselines ignore area, rooms, and dependencies.
- Commune/type improves validation error descriptively; no significance or causal claim is made. MAE is a sample-average error, not an individual prediction interval or guarantee.
- The median reduces sensitivity to isolated extreme training prices, but does not resolve target quality, partial rights, incomplete departmental transactions, repeated-property/parcel effects, or market changes.
- Target is the recorded transaction total for dwelling plus recorded dependencies. Results apply only to the selected cohort, not every Yvelines sale.
- Eighteen unit tests pass across extraction, splits, and baselines. Baseline tests check training medians, small/unseen-group fallbacks, prediction independence from evaluation labels, and hand-calculated errors.
- Next: compare a feature-based absolute-error regressor on the identical 2024 cohort, fitting preprocessing on training data only; evaluate parcel-overlap sensitivity before any product claim. Keep 2025 out of model selection.
