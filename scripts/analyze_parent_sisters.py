import pandas as pd
import json

unlab = pd.read_csv("unlabelled_data.csv")
test = pd.read_csv("Test_Masked.csv")

def get_base_id(rid):
    s = str(rid).strip()
    return s[:6] if len(s) == 9 else s

unlab['base_id'] = unlab['record_id'].apply(get_base_id)
test['base_id'] = test['record_id'].apply(get_base_id)

unlab_by_base = {}
for _, row in unlab.iterrows():
    b = row['base_id']
    if b not in unlab_by_base:
        unlab_by_base[b] = []
    unlab_by_base[b].append(row)

has_specs_cnt = 0
has_nut_cnt = 0
has_desc_cnt = 0

for _, t_row in test.iterrows():
    b = t_row['base_id']
    if b in unlab_by_base:
        sisters = unlab_by_base[b]
        if any(pd.notna(s.get('Specifications')) for s in sisters):
            has_specs_cnt += 1
        if any(pd.notna(s.get('Nutritional Information')) and str(s.get('Nutritional Information')).strip() not in ['{}', 'nan', ''] for s in sisters):
            has_nut_cnt += 1
        if any(pd.notna(s.get('Product Description')) for s in sisters):
            has_desc_cnt += 1

print(f"Test products with parent in unlabelled:")
print(f"  Total: 255")
print(f"  Parent has Specifications: {has_specs_cnt}")
print(f"  Parent has Nutritional Info: {has_nut_cnt}")
print(f"  Parent has Description: {has_desc_cnt}")
