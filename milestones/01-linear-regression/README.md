# Milestone 01, Linear Regression

## Goal

Predict a property's price using its surface area.

## Model

Feature:

- `surface_m2`

Label:

- `price`

The controlled dataset contains 200 synthetic properties. It was generated with an underlying rate of `€3,500/m²` plus normally distributed random noise with a standard deviation of `€30,000`.

The data was split into 160 training rows and 40 test rows using `random_state=42`.

The model learned approximately:

- Weight: `3605`
- Bias: `-9306`

## What I learned

The weight `≈ 3605` means that each additional `1 m²` increases the model's predicted price by about **€3,605**.

The bias `≈ -9306` is the predicted value when `surface_m2 = 0`. In this project, this value does not have a useful real-world interpretation, but it defines where the regression line intersects the Y axis.

## Model evaluation

- MAE: `≈ €24,616`
- MSE: `≈ 945,544,753 euros²`
- RMSE: `≈ €30,750`

`MAE ≈ €24,616` means that, on average, the model's predicted price differs from the actual price by about **€24,616**.

RMSE is higher because it penalizes larger prediction errors more strongly.

MSE is expressed in squared euros, so it is mathematically useful but less intuitive in business terms.

## Example prediction

For a property of:

`72 m²`

the model predicts approximately:

`€250,264`

## Key concepts

- Feature
- Label
- Weight
- Bias
- Linear regression
- Train/test split
- Prediction
- Error
- MAE
- MSE
- RMSE

## Result

I trained and evaluated my first machine learning model for the Real Estate AI Intelligence Platform.

`LinearRegression.fit()` performs real training by solving the least-squares problem with numerical linear algebra. Unlike the conceptual gradient-descent exercises in MLCC, this scikit-learn model does not expose a learning rate, epochs, or batch size.

## Limitations

- The dataset is synthetic.
- Surface area is the only feature.
- Location, condition, rooms, floor, property type, and energy rating are not included.
- The metrics measure performance on this controlled dataset and must not be presented as real-market accuracy.

## User-facing capability

The current interface needs only a surface-area input, an estimate action, and the estimated property value. Model metrics remain in engineering documentation rather than the end-user UI.
