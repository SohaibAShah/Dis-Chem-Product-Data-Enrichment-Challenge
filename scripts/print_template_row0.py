import pandas as pd
import json

df = pd.read_csv("template.csv")
print("Template columns:", list(df.columns))
print("Sample row 0:")
row0 = df.iloc[0].to_dict()
for k, v in row0.items():
    print(f"  {k}: {repr(v)}")
