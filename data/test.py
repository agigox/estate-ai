import pandas as pd

data = {
  "surface_m2": [72],
  "listed_price": [220000]
}

#load data into a DataFrame object:
df = pd.DataFrame(data)

languages = ['Spanish', 'English', 'Russian', 'Chinese']
ids = [1, 2, 3]

lst = list(zip(languages, ids))
for language, index in lst:
    print(f'Index {index}: {language}')

