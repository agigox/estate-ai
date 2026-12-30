# DVF regression 01 — validation experiment

Update, 30 November 2026: frozen 2025 metrics reproduced without tuning; [aggregate report](dvf-holdout-2026-11-30.json) and [current evidence](local-evaluation.md). The bounded local API and Next.js simulator now exist; see the [serving contract](api-prototype-contract.md). Historical serving-next-step statements below refer to the earlier experiment, not today's implementation. Public deployment and production reliability remain unverified.

Verified 2026-10-06 with scikit-learn 1.7.2. Experimental model, not deployed or persisted as a serving artifact.

## Frozen 2025 evaluation — completed

Run `LOKY_MAX_CPU_COUNT=2 .venv/bin/python notebooks/dvf_regression.py --holdout` after the validation experiment. It checks the previous estimator settings, feature list, library version, training hash, and reproduced training metrics. Training remains 2022–2023; 2024 is not added. No tuning or price exclusions were introduced for this evaluation.

| Metric, all 12,407 selected 2025 sales | Baseline | Feature model |
|---|---:|---:|
| Mean absolute error | €104,309.45 | €67,988.79 |
| Median absolute error | €65,000.00 | €40,010.11 |
| 90th-percentile absolute error | €238,677.00 | €155,679.97 |

- Apartments: 7,851 sales, model MAE €51,822.26; houses: 4,556, MAE €95,847.30.
- Training-seen parcels: 7,092 sales, MAE €53,365.81; unseen parcels: 5,315, MAE €87,500.77. This is a slice diagnostic, not parcel-disjoint retraining.
- Flagged prices: 59 sales, model MAE €387,351.86 versus baseline €321,801.36; unflagged: 12,348, model MAE €66,462.84. Headline metrics retain every selected sale.
- Predictions finite and positive; no claim of calibrated uncertainty. Lower mean/median errors than baseline do not establish individual-property reliability or current-2026 market accuracy.
- Prior 2025 quality inspection was disclosed; this is not a pristine untouched test set. Now that scores are observed, do not reuse 2025 for tuning while calling it independent final evaluation.
- Full local report: `data/processed/dvf/2026-10-06/regression-v1/holdout_metrics.json`. Validation report unchanged; 21 unit tests pass.
- Next: agree a bounded experimental/demo serving scope, supported inputs, warning/refusal behavior, and acceptance criteria before packaging the model/API. Data semantics, dependency-input mapping, and sparse local support remain unresolved; production readiness is not established.

## Reproduce

```bash
LOKY_MAX_CPU_COUNT=2 .venv/bin/python notebooks/dvf_regression.py
LOKY_MAX_CPU_COUNT=2 .venv/bin/python -W error::FutureWarning -m unittest discover -s tests -v
```

The environment setting avoids a harmless physical-core-detection warning in the local sandbox; training is limited to two threads. Report: `data/processed/dvf/2026-10-06/regression-v1/validation_metrics.json` (ignored by Git).

## Fixed method

- Train: 27,894 sales from 2022–2023. Validation: all 10,323 selected 2024 sales; no price-based exclusions or clipping.
- Features: built area, main-room count, commune, property type, recorded-dependency indicator. Target: dwelling-plus-dependencies transaction value.
- Training-only one-hot encoding of commune/type, unknown categories ignored; other columns pass through. No scaling needed for this tree-based experiment.
- HistGradientBoostingRegressor: absolute-error loss, 100 iterations, learning rate 0.1, at most 31 leaves, minimum 20 samples per leaf, seed 42. No hyperparameter search. Early stopping disabled to avoid an implicit random validation split.
- Split hashes, raw parcel-source hashes, transaction separation, and date ordering checked. No `holdout.csv` read or 2025 model evaluation.
- [Official pipeline example](https://scikit-learn.org/stable/auto_examples/ensemble/plot_gradient_boosting_categorical.html) and [estimator reference](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html).

## Results on identical validation rows

| Metric | Commune/type baseline | Feature model |
|---|---:|---:|
| Mean absolute error | €107,038.79 | €69,806.68 |
| Median absolute error | €65,875.00 | €41,791.35 |
| 90th-percentile absolute error | €239,000.00 | €158,359.61 |

MAE is about 34.8% lower, descriptively; no statistical-significance or production-accuracy claim.

| Validation slice | Sales | Baseline MAE | Model MAE |
|---|---:|---:|---:|
| Apartments | 6,674 | €93,971.82 | €54,987.50 |
| Houses | 3,649 | €130,938.21 | €96,910.86 |
| Parcels present in training | 5,989 | €86,200.21 | €53,761.76 |
| Parcels absent from training | 4,334 | €135,834.89 | €91,978.57 |
| Price-review flagged | 59 | €386,852.47 | €430,571.09 |
| Not price-review flagged | 10,264 | €105,430.35 | €67,732.91 |

- Parcel slices evaluate the same trained model, not a parcel-disjoint retraining experiment. Shared parcels can contain different dwellings; slice differences are not proof of memorization or causality.
- Training MAE: €83,144.28; training median error: €36,854.72. Mean and median tell different stories with extreme targets; lower validation MAE alone is not evidence of no overfitting.
- Validation predictions are finite and positive, approximately €35,414–€1,799,123; this is not a calibrated prediction interval or a supported-input boundary.
- Twenty tests pass, including training-only category vocabulary, unseen-category handling, and exclusion of target/review columns from preprocessing.

## Limits and next step

- Flagged-record MAE is worse than baseline despite overall improvement. Unresolved rights/transfers, exceptional prices, departmental grouping, land, condition, and missing detailed dependency information remain limitations.
- No guarantee for an individual property; commune support and unknown-category behavior require an explicit serving policy. Dependency presence in DVF is not identical to a user's declaration of physical parking/cellar presence.
- The frozen 2025 evaluation is now recorded above; do not tune this configuration using its scores. Decide serving scope and acceptance criteria before API/frontend/deployment.
