# Milestone 03 — Classification

## Goal and data

Evaluate the Milestone 02 good-deal classifier using the same synthetic data and model settings.

- Notebook: `notebooks/03-classification.ipynb`; runs independently.
- Dataset: `data/properties_logistic.csv`, 400 rows.
- Features: `surface_m2`, `listed_price`; label: `good_deal`.
- Positive class `1`: a good deal under the generator's 10% discount rule.
- Split: 320 training / 80 test rows, `random_state=42`.
- Test labels: 67 negatives and 13 positives.
- Model: `LogisticRegression()`, trained on training rows only.

## Implementation and verified results

Clean kernel execution on 2026-09-25 reproduced the following results.

Confusion matrix at the default 50% decision boundary (rows = actual, columns = predicted):

| | Predicted 0 | Predicted 1 |
|---|---:|---:|
| Actual 0 | 64 TN | 3 FP |
| Actual 1 | 2 FN | 11 TP |

- Accuracy: 93.75% (75 / 80).
- Precision: 78.57142857142857% (11 / 14).
- Recall: 84.61538461538461% (11 / 13).
- F1: 81.48148148148148%.
- Always-predict-0 baseline accuracy: 83.75%; its recall is 0%.
- ROC-AUC: 0.9609644087256027, calculated from probabilities.
- Prediction bias: +3.8638854766253283 percentage points.
- Actual positive rate: 16.25%; mean predicted probability: approximately 20.11%.

## Practical interpretation

- False positives: 3 properties incorrectly presented as good deals.
- False negatives: 2 real good deals missed.
- Example: test row 33 has actual class 1 and predicted class 0, a false negative.
- Accuracy exceeds the simple baseline by 10 percentage points.
- AUC measures ranking, not the percentage of correct class predictions.
- Positive prediction bias means average predicted probability exceeds the observed positive rate; it does not establish unfairness or full calibration quality.

## Threshold experiment

| Threshold | Predicted good deals | TP | FP | Precision | Recall |
|---|---:|---:|---:|---:|---:|
| 50% | 14 | 11 | 3 | 78.57% | 84.62% |
| 30% | 20 | 12 | 8 | 60.00% | 92.31% |

Lowering the threshold finds one additional real good deal but creates five additional false alarms. This experiment demonstrates the precision/recall tradeoff; it does not select a production threshold.

## Theory and library implementation

Counts and precision, recall, F1, and accuracy are calculated explicitly with pandas to make MLCC formulas visible. The confusion matrix is assembled as a DataFrame. ROC-AUC uses scikit-learn's `roc_auc_score(y_test, test_probabilities)`. No new model family was introduced.

## Limitations

- Synthetic data and a small test set do not establish real-world reliability.
- The inherited negative listed-price outlier remains for Numerical Data.
- Threshold comparisons on this test set are educational. Future threshold selection requires validation data and a separate untouched final test set.
- No calibration method, ROC plot, multiclass model, or production threshold selection was implemented.

## User-facing change

No Figma edit is needed: this milestone evaluates existing predictions without introducing a new user-facing capability. Keep technical evaluation in notebooks and engineering notes.

## Next step

Complete the MLCC Numerical Data module and exercises before the Milestone 04 implementation challenge. Optional Arabic/French translations and a user-requested commit remain separate.

