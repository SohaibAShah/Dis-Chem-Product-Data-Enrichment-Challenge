import pandas as pd
import json

df = pd.read_csv("submissions/submission_bulletproof.csv")
print("Total rows:", len(df))

# Let's inspect nutritional_information
print("=== Inspecting nutritional_information ===")
for idx, v in df["nutritional_information"].dropna().items():
    print(f"Row {idx} (ID {df.iloc[idx]['article_id']}): {v}")

# Let's inspect dimensions
print("\n=== Inspecting dimensions (first 5) ===")
for idx, v in df["dimensions"].dropna().head().items():
    print(f"Row {idx} (ID {df.iloc[idx]['article_id']}): {v}")

# Let's inspect product_specifications 'other'
print("\n=== Inspecting product_specifications 'other' (first 5) ===")
for idx, v in df["product_specifications"].dropna().head().items():
    try:
        ps = json.loads(v)
        print(f"Row {idx}: other={ps.get('other')}")
    except Exception as e:
        print(f"Row {idx}: error {e}")
