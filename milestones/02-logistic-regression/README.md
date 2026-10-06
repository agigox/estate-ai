# Milestone 02 — Logistic Regression

## Goal

Estimate the probability that a listed property is a good deal, then convert that probability into class `0` or `1`.

## Data

- Synthetic dataset: 400 properties.
- Features: `surface_m2` and `listed_price`.
- Label: `good_deal` (`0` = not a good deal, `1` = good deal).
- Hidden teaching-only value: `market_price` is used to generate the label but is not saved or given to the model.
- Label rule: `listed_price <= market_price * 0.90`.
- Class distribution: 327 class `0` rows and 73 class `1` rows.
- Split: 80% training and 20% testing with `random_state=42`.

## Implementation

- Trained `sklearn.linear_model.LogisticRegression` on 320 rows.
- Kept 80 unseen rows for evaluation.
- Used `predict_proba()` for the probability of `good_deal = 1`.
- Used `predict()` for the final class selected with the default decision threshold.
- Evaluated probability quality with log loss.

The model first calculates an internal score:

`z = weight_surface × surface_m2 + weight_price × listed_price + bias`

The sigmoid function converts `z` to a probability between `0` and `1`. The decision threshold converts that probability to a class.

## Verified results

- Classes: `[0, 1]`.
- Surface weight: `0.182690095`.
- Listed-price weight: `-0.0000628082981`.
- Bias: `0.22997292261370755`.
- Test log loss: `0.19474756502299875`.

Example for a 72 m² property listed at €220,000:

- Good-deal probability: `39.31320156579382%`.
- Predicted class: `0`.
- Interpretation: the model estimates a 39.31% chance of class `1`; the default threshold therefore selects class `0`.

## Concepts verified

- `z` is an internal score, not a probability.
- Sigmoid transforms `z` into a probability.
- Probability expresses the model's estimate for class `1`.
- The threshold decides which class is returned.
- Log loss penalizes wrong, confident probability predictions strongly.

## User-facing change

The current-product Figma screen now accepts surface and listed price, then displays the estimated property value, good-deal probability, and plain-language classification. It also warns that the prototype uses synthetic data and can be wrong.

## Limitations

- Synthetic data does not demonstrate real-world accuracy.
- The generated CSV contains one negative `listed_price`; cleaning it is postponed to the Numerical Data milestone.
- The label depends on a synthetic hidden market price and a fixed 10% discount rule.
- The classes are imbalanced: only 18.25% of rows are class `1`.
- Log loss alone is not a complete classification evaluation.
- No probability calibration, validation set, cross-validation, or real property features are included.

## Next step

Milestone 03, Classification: evaluate class decisions using a confusion matrix, precision, recall, and other appropriate classification metrics.
