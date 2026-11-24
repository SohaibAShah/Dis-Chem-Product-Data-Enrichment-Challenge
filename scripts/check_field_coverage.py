import pandas as pd
import json

df = pd.read_csv("submissions/submission_v5_cross_catalog_crlf_bom.csv")
print("Total rows:", len(df))

def is_empty(val):
    if pd.isna(val):
        return True
    s = str(val).strip()
    if s in ["", "[]", "{}", '{"height":"","width":"","depth":"","unit":""}', '{"value":"","unit":""}', '{"serving_size":{"value":"","unit":""},"per_100g":{},"per_serving":{}}', '{"shade":[],"flavour":[],"fragrance":[],"other":[]}']:
        return True
    return False

for col in df.columns:
    empty_cnt = df[col].apply(is_empty).sum()
    filled_cnt = len(df) - empty_cnt
    pct = (filled_cnt / len(df)) * 100
    print(f"  {col:25} | Filled: {filled_cnt:4} / {len(df)} ({pct:5.1f}%)")
