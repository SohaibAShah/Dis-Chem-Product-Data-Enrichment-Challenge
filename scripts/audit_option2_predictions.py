import pandas as pd
import json

df = pd.read_csv("submissions/submission_option2_scaffolded.csv")
print("Total rows:", len(df))

# 1. Check dimensions
print("=== NON-EMPTY DIMENSIONS ===")
dim_count = 0
for idx, row in df.iterrows():
    d = json.loads(row["dimensions"])
    if any(d.get(k) for k in ["height", "width", "depth"]):
        dim_count += 1
        if dim_count <= 10:
            print(f"Row {idx} (ID {row['article_id']}): {d}")
print(f"Total non-empty dimensions: {dim_count}")

# 2. Check nutritional information
print("\n=== NON-EMPTY NUTRITIONAL INFORMATION ===")
nut_count = 0
for idx, row in df.iterrows():
    n = json.loads(row["nutritional_information"])
    if n.get("per_100g") or n.get("per_serving") or n.get("serving_size", {}).get("value"):
        nut_count += 1
        print(f"Row {idx} (ID {row['article_id']}): {n}")
print(f"Total non-empty nutrition: {nut_count}")

# 3. Check weight
print("\n=== NON-EMPTY WEIGHT (first 10) ===")
wt_count = 0
for idx, row in df.iterrows():
    w = json.loads(row["weight"])
    if w.get("value"):
        wt_count += 1
        if wt_count <= 10:
            print(f"Row {idx} (ID {row['article_id']}): {w}")
print(f"Total non-empty weight: {wt_count}")

# 4. Check product specifications (first 5 non-empty)
print("\n=== NON-EMPTY PRODUCT SPECS (first 5) ===")
ps_count = 0
for idx, row in df.iterrows():
    ps = json.loads(row["product_specifications"])
    if ps.get("packaging_type") or ps.get("application_area") or ps.get("pack_size", {}).get("value") or ps.get("other"):
        ps_count += 1
        if ps_count <= 5:
            print(f"Row {idx} (ID {row['article_id']}): {ps}")
print(f"Total non-empty product specs: {ps_count}")
