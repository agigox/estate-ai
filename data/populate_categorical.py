from pathlib import Path

import pandas as pd
import numpy as np

np.random.seed(42)

surface_m2 = np.random.randint(20, 150, 400)
# Randomly assign one property type to each of the 400 properties.
property_type = np.random.choice(["apartment", "house", "studio"], size=400)
# Define an illustrative price adjustment in euros for each property type.
type_adjustments = {"apartment": 0, "house": 40000, "studio": -15000}

# Find the price adjustment for each generated property.
type_effect = pd.Series(property_type).map(type_adjustments).to_numpy()
# Generate a market price using surface, property type, and random noise.
market_price = surface_m2 * 3500 + type_effect + np.random.normal(0, 30_000, 400)
listed_price = market_price + np.random.normal(0, 40_000, 400)
good_deal = listed_price <= market_price * 0.90

df = pd.DataFrame({
    "surface_m2": surface_m2,
    "listed_price": listed_price.round(2),
    "good_deal": good_deal.astype(int),
     "property_type": property_type,
})
output_file = Path(__file__).parent / "properties_categorical.csv"

df.to_csv(output_file, index=False)