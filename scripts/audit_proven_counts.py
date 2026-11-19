import pandas as pd
import json

df = pd.read_csv('submissions/submission_rank_jumper_crlf_bom.csv')
print("Total rows:", len(df))

for col in df.columns:
    non_empty = 0
    for val in df[col]:
        if pd.isna(val) or val is None:
            continue
        s = str(val).strip()
        if not s:
            continue
        # check empty JSON
        if s in ["[]", "{}"]:
            continue
        if s == '{"shade": [], "flavour": [], "fragrance": [], "other": []}':
            continue
        if s == '{"pack_size": {"value": "", "unit": ""}, "application_area": [], "packaging_type": "", "packaging_material": [], "other": []}':
            continue
        if s == '{"value": "", "unit": ""}':
            continue
        if s == '{"height": "", "width": "", "depth": "", "unit": ""}':
            continue
        if s == '{"serving_size": {"value": "", "unit": ""}, "per_100g": {}, "per_serving": {}}':
            continue
        non_empty += 1
    print(f"  {col}: {non_empty} non-empty ({non_empty/len(df)*100:.1f}%)")
