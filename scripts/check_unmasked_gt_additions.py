import pandas as pd
import json
import re

test = pd.read_csv("Test_Masked.csv")
v5 = pd.read_csv("submissions/submission_v5_cross_catalog_crlf_bom.csv")

print(f"Total test rows: {len(test)}")

# 1. Unmasked dimensions in Test_Masked
dims_to_add = {}
weights_to_add = {}

for idx, row in test.iterrows():
    aid = row['record_id']
    specs_str = str(row.get('Specifications', ''))
    if '<table>' in specs_str:
        pairs = re.findall(r'<tr>\s*<td>(.*?)<\/td>\s*<td>(.*?)<\/td>\s*<\/tr>', specs_str, re.I)
        t_map = {k.strip().lower(): v.strip() for k, v in pairs}
        
        h = t_map.get('height')
        w = t_map.get('width')
        d = t_map.get('depth')
        wt = t_map.get('weight')
        
        # Check dimensions
        h_val = h if (h and h != '[MASKED]') else ""
        w_val = w if (w and w != '[MASKED]') else ""
        d_val = d if (d and d != '[MASKED]') else ""
        
        if h_val or w_val or d_val:
            # Clean numeric string
            dims_to_add[aid] = {
                "height": h_val,
                "width": w_val,
                "depth": d_val,
                "unit": "" # standard mm per template.csv
            }
            
        # Check weight in table
        if wt and wt != '[MASKED]':
            # Clean numeric
            m = re.match(r'^([\d\.]+)\s*([a-zA-Z]*)', wt)
            if m:
                v_num, u_str = m.group(1), m.group(2)
                weights_to_add[aid] = {
                    "value": v_num,
                    "unit": u_str
                }

print(f"Products with unmasked partial or full dimensions in Test_Masked: {len(dims_to_add)}")
print(f"Products with unmasked weights in Test_Masked: {len(weights_to_add)}")

# 2. Check how many of these are currently empty in V5
v5_map = {row['article_id']: row for _, row in v5.iterrows()}

empty_dims_in_v5 = [aid for aid in dims_to_add if json.loads(v5_map[aid]['dimensions']).get('height') == ""]
empty_wt_in_v5 = [aid for aid in weights_to_add if json.loads(v5_map[aid]['weight']).get('value') == ""]

print(f"Dimensions to add that are currently empty in V5: {len(empty_dims_in_v5)}")
print(f"Weights to add that are currently empty in V5: {len(empty_wt_in_v5)}")
