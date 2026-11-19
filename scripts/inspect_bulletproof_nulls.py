import pandas as pd
import json

df = pd.read_csv("submissions/submission_bulletproof.csv")
print("Total rows:", len(df))

for col in df.columns:
    nulls = df[col].isna().sum()
    print(f"Column {col}: nulls={nulls}, non-nulls={len(df)-nulls}")
