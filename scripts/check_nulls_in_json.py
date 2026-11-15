import json
import pandas as pd

df = pd.read_csv("submissions/submission_clean.csv")

null_violations = []
for idx, row in df.iterrows():
    art_id = row["article_id"]
    
    # Check product_specifications
    ps_raw = row["product_specifications"]
    if pd.notna(ps_raw):
        try:
            ps = json.loads(ps_raw)
            if ps.get("pack_size") is None:
                null_violations.append((idx, art_id, "product_specifications.pack_size is None"))
            elif isinstance(ps.get("pack_size"), dict):
                if ps["pack_size"].get("value") is None or ps["pack_size"].get("unit") is None:
                    null_violations.append((idx, art_id, "pack_size value/unit is None"))
            if ps.get("packaging_type") is None:
                null_violations.append((idx, art_id, "product_specifications.packaging_type is None"))
        except Exception as e:
            null_violations.append((idx, art_id, f"JSON parse error in product_specifications: {e}"))
            
    # Check dimensions
    dim_raw = row["dimensions"]
    if pd.notna(dim_raw):
        try:
            dim = json.loads(dim_raw)
            for k in ["height", "width", "depth", "unit"]:
                if dim.get(k) is None:
                    null_violations.append((idx, art_id, f"dimensions.{k} is None"))
        except Exception as e:
            null_violations.append((idx, art_id, f"JSON parse error in dimensions: {e}"))

    # Check weight
    w_raw = row["weight"]
    if pd.notna(w_raw):
        try:
            w = json.loads(w_raw)
            for k in ["value", "unit"]:
                if w.get(k) is None:
                    null_violations.append((idx, art_id, f"weight.{k} is None"))
        except Exception as e:
            null_violations.append((idx, art_id, f"JSON parse error in weight: {e}"))

print(f"Total schema null violations found: {len(null_violations)}")
if null_violations:
    print("Sample violations:")
    for v in null_violations[:15]:
        print(" ", v)
