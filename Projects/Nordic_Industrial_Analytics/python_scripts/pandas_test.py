import pandas as pd

print("Pandas version:", pd.__version__)

data = {
    "Name": ["Arun", "John", "David"],
    "Age": [43, 35, 40]
}

df = pd.DataFrame(data)

print(df)
