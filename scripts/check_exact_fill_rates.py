import pandas as pd
import json

df = pd.read_csv("submissions/submission_v5_cross_catalog_crlf_bom.csv")
test_df = pd.read_csv("Test_Masked.csv")

# Text fields
print("=== TEXT FIELDS ===")
for c in ["online_name", "short_description", "long_description"]:
    cnt = sum(1 for v in df[c] if pd.notna(v) and str(v).strip())
    print(f"  {c:25}: {cnt} / {len(df)}")

# Structured fields
print("\n=== STRUCTURED FIELDS (Non-trivial values) ===")
# ingredient_information: list with >= 1 item
ing_cnt = sum(1 for v in df['ingredient_information'] if len(json.loads(v)) > 0)
print(f"  ingredient_information   : {ing_cnt} / {len(df)} (Allowed: 780)")

# storage_instructions: list with >= 1 item
stor_cnt = sum(1 for v in df['storage_instructions'] if len(json.loads(v)) > 0)
print(f"  storage_instructions     : {stor_cnt} / {len(df)} (Allowed: 1157)")

# variant_attributes: at least one non-empty list
def has_variant(v):
    d = json.loads(v)
    return any(len(d.get(k, [])) > 0 for k in ['shade', 'flavour', 'fragrance', 'other'])
var_cnt = sum(1 for v in df['variant_attributes'] if has_variant(v))
print(f"  variant_attributes       : {var_cnt} / {len(df)} (Allowed: 1140)")

# product_specifications: pack_size non-empty or any other key
def has_spec(v):
    d = json.loads(v)
    if d.get('pack_size', {}).get('value'): return True
    if d.get('application_area'): return True
    if d.get('packaging_type'): return True
    if d.get('packaging_material'): return True
    if d.get('other'): return True
    return False
spec_cnt = sum(1 for v in df['product_specifications'] if has_spec(v))
print(f"  product_specifications   : {spec_cnt} / {len(df)} (Allowed: 1157)")

# weight: value non-empty
wt_cnt = sum(1 for v in df['weight'] if json.loads(v).get('value'))
print(f"  weight                   : {wt_cnt} / {len(df)} (Allowed: 1157)")

# dimensions: height non-empty
dim_cnt = sum(1 for v in df['dimensions'] if json.loads(v).get('height'))
print(f"  dimensions               : {dim_cnt} / {len(df)} (Allowed: 1157)")

# nutritional_information: per_100g non-empty
nut_cnt = sum(1 for v in df['nutritional_information'] if json.loads(v).get('per_100g'))
print(f"  nutritional_information  : {nut_cnt} / {len(df)} (Allowed: 299)")
