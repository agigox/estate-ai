# Milestone 04 — Numerical Data

## Goal and data

Inspect and clean numerical features, apply training-only Z-score scaling, and compare raw and scaled logistic regression.

- Notebook: `notebooks/04-numerical-data.ipynb`.
- Source: `data/properties_logistic.csv`, 400 synthetic rows.
- Features: `surface_m2`, `listed_price`; label: `good_deal`.
- Invalid example: index 345, surface 20 m², listed price -€15,891.29, label 1.
- Keep `listed_price > 0` in a separate `df_clean`: 399 rows; original CSV remains unchanged.
- Clean data has no missing values or exact duplicate rows.
- This is a fixed domain validity rule, not a statistically learned outlier threshold.

## Implementation

- Inspect summary statistics with `describe()` and feature distributions with histograms.
- Split cleaned data: 319 training / 80 test rows, `test_size=0.2`, `random_state=42`.
- Calculate `train_mean` and `train_std` from training features only; use `std(ddof=0)`.
- Transform training, test, and new inputs with `(X - train_mean) / train_std`.
- Train two default `LogisticRegression()` models on identical rows: raw features versus scaled features.
- Evaluate both using class-1 probabilities and test log loss.

## Results

Clean-kernel verification date: 2026-10-06.

| Training statistic | surface_m2 | listed_price |
|---|---:|---:|
| Mean | 84.990596 | 303236.227806 |
| Population standard deviation | 38.447333 | 141275.926344 |

Scaled training means are approximately zero (floating-point residuals around 1e-16), and population standard deviations are 1.

| Model | Test log loss |
|---|---:|
| Raw features | 0.257874929579486 |
| Scaled features | 0.26966782270367917 |

Raw features have slightly lower loss in this experiment. Scaling is not guaranteed to improve test performance. Default regularization is sensitive to feature scale, so keeping the same model settings does not make the two fitted models mathematically equivalent. This run alone does not isolate the cause of the difference.

## New-property example

- Input: 72 m², listed price €220,000.
- Apply the saved training mean and standard deviation.
- Scaled-model good-deal probability: 31.024799086497%.
- At a 50% threshold, this probability corresponds to class 0 (interpretation; the notebook prints probability only).

## Concepts and practical meaning

Scaling defines the representation the model learns. Reuse the training transformation for every prediction; do not fit it on test data or on the new property. A single property has zero population standard deviation, making its own Z-score undefined.

The implementation uses explicit pandas arithmetic to show the formula rather than a reusable preprocessing pipeline. Binning, clipping, log scaling, and polynomial features were covered in notes but were not implemented.

## Limitations and next step

- Synthetic data does not establish real-world reliability.
- Filtering before re-splitting changes the test membership versus Milestones 02–03, even with the same seed. Their scores are not directly comparable.
- The histograms describe the full cleaned dataset; no learned clipping or binning thresholds are selected from them.
- No hyperparameter tuning, validation set, production model selection, or model export was performed.
- Zero-variance features and missing values would need explicit handling in future datasets.
- The user needed a worked explanation of training-statistic reuse; independent conceptual mastery is not claimed.
- No Figma change: this preprocessing experiment adds no new user-facing flow and does not replace the existing product model.
- Next course module: Working with Categorical Data, before the Milestone 05 challenge.
- Arabic/French translations remain optional; commit only on user request.

