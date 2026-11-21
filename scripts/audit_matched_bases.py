import pandas as pd
import json
import re

test_df = pd.read_csv("Test_Masked.csv")
unlabelled_df = pd.read_csv("unlabelled_data.csv")

def get_base_id(rid):
    s = str(rid).strip()
    if len(s) == 9 and s.endswith(('001', '002', '003', '004', '005', '006', '007', '008', '009', '010', '011', '012', '013', '014', '015')):
        return s[:6]
    return s

test_df["base_id"] = test_df["record_id"].apply(get_base_id)
unlabelled_df["base_id"] = unlabelled_df["record_id"].apply(get_base_id)

test_base_map = {}
for idx, r in test_df.iterrows():
    b = r["base_id"]
    test_base_map.setdefault(b, []).append(r["record_id"])

unlabelled_base_map = {}
for idx, r in unlabelled_df.iterrows():
    b = r["base_id"]
    unlabelled_base_map.setdefault(b, []).append(r)

matched_bases = set(test_base_map.keys()).intersection(set(unlabelled_base_map.keys()))
print(f"Total matched bases: {len(matched_bases)}")

specs_available = 0
nutrition_available = 0
desc_available = 0

for b in matched_bases:
    u_list = unlabelled_base_map[b]
    has_specs = any(pd.notna(u.get("Specifications")) and "<table>" in str(u.get("Specifications")) for u in u_list)
    has_nut = any(pd.notna(u.get("Nutritional Information")) and str(u.get("Nutritional Information")).strip() not in ["{}", "nan", ""] for u in u_list)
    has_desc = any(pd.notna(u.get("Product Description")) and len(str(u.get("Product Description")).strip()) > 30 for u in u_list)
    
    if has_specs: specs_available += 1
    if has_nut: nutrition_available += 1
    if has_desc: desc_available += 1

print(f"Bases with unlabelled Specifications table: {specs_available}/{len(matched_bases)}")
print(f"Bases with unlabelled Nutritional Information: {nutrition_available}/{len(matched_bases)}")
print(f"Bases with unlabelled Product Description: {desc_available}/{len(matched_bases)}")
