from pathlib import Path

import pandas as pd
import numpy as np

np.random.seed(42)

surface_m2 = np.random.randint(20, 150, 400)
market_price = surface_m2 * 3500 + np.random.normal(0, 30_000, 400)
listed_price = market_price + np.random.normal(0, 40_000, 400)
good_deal = listed_price <= market_price * 0.90

df = pd.DataFrame({
    "surface_m2": surface_m2,
    "listed_price": listed_price.round(2),
    "good_deal": good_deal.astype(int)
})
output_file = Path(__file__).parent / "properties_logistic.csv"

df.to_csv(output_file, index=False)