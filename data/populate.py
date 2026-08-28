from pathlib import Path

import pandas as pd
import numpy as np

np.random.seed(42)

surface_m2 = np.random.randint(20, 150, 200)
price = surface_m2 * 3500 + np.random.normal(0, 30000, 200)

df = pd.DataFrame({
    "surface_m2": surface_m2,
    "price": price
})
output_file = Path(__file__).parent / "properties.csv"

df.to_csv(output_file, index=False)