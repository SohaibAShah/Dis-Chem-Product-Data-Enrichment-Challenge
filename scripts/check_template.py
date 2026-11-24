import pandas as pd
import json

template = pd.read_csv("template.csv")
print("Columns in template.csv:", list(template.columns))
print(f"Template rows: {len(template)}")
for c in template.columns:
    print(f"\n--- {c} ---")
    val = template.iloc[0][c]
    print(val)
