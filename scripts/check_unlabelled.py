import pandas as pd

df = pd.read_csv("unlabelled_data.csv", nrows=10)
print("Columns in unlabelled_data.csv:")
print(list(df.columns))
print(f"\nShape: {df.shape}")
print(df.head(2))
