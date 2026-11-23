import pandas as pd
import json
import re

unlab = pd.read_csv("unlabelled_data.csv")
test = pd.read_csv("Test_Masked.csv")

print(f"Unlabelled columns: {list(unlab.columns)}")

# How many unlabelled rows have Ingredients in Product Description?
unlab_desc = unlab['Product Description'].dropna().astype(str)
ing_in_desc = unlab_desc[unlab_desc.str.contains(r'ingredient', case=False)]
print(f"Unlabelled rows with 'ingredient' in Product Description: {len(ing_in_desc)}")

# How many unlabelled rows have Storage in Product Description?
stor_in_desc = unlab_desc[unlab_desc.str.contains(r'storage|store in|keep in|cool, dry', case=False)]
print(f"Unlabelled rows with storage hints in Product Description: {len(stor_in_desc)}")

# What about test rows? Does Test_Masked have ingredients in unmasked text?
test_desc = test['Product Description'].dropna().astype(str)
test_ing_in_desc = test_desc[test_desc.str.contains(r'ingredient', case=False)]
print(f"Test rows with 'ingredient' in Product Description: {len(test_ing_in_desc)}")

# Let's inspect test rows where ingredient is in Product Description
v5 = pd.read_csv("submissions/submission_v5_cross_catalog_crlf_bom.csv")
v5_map = {row['article_id']: row for _, row in v5.iterrows()}

test_ing_candidates = []
for _, row in test.iterrows():
    rid = row['record_id']
    dnp = str(row.get('do_not_predict_fields', '[]'))
    if 'ingredient_information' in dnp:
        continue
    
    desc = str(row.get('Product Description', ''))
    short_d = str(row.get('Short Description', ''))
    full_t = desc + " " + short_d
    
    m = re.search(r'ingredients?[:\s\-]+([^.]+)', full_t, flags=re.I)
    if m:
        cur_v5_ing = v5_map[rid]['ingredient_information']
        test_ing_candidates.append({
            'record_id': rid,
            'name': row.get('Product Name'),
            'extracted': m.group(1).strip()[:100],
            'cur_v5': cur_v5_ing
        })

print(f"\nTest rows with extractable ingredients in existing unmasked text (and not in dnp): {len(test_ing_candidates)}")
for c in test_ing_candidates[:5]:
    print(c)
