import pandas as pd
import json
import re

test = pd.read_csv("Test_Masked.csv")
v5 = pd.read_csv("submissions/submission_v5_cross_catalog_crlf_bom.csv")

unmasked_dims = []
unmasked_wts = []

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
        
        # Check if height, width, depth are not masked
        if h and h != '[MASKED]' and w and w != '[MASKED]' and d and d != '[MASKED]':
            unmasked_dims.append((aid, row['Product Name'], h, w, d))
            
        if wt and wt != '[MASKED]':
            unmasked_wts.append((aid, row['Product Name'], wt))

print(f"Products in Test_Masked with 100% UNMASKED (Height, Width, Depth): {len(unmasked_dims)}")
print(f"Products in Test_Masked with 100% UNMASKED Weight: {len(unmasked_wts)}")

print("\nSample 5 Unmasked Dimensions directly from Test_Masked:")
for item in unmasked_dims[:5]:
    print(f"  ID {item[0]} | {item[1]} -> H={item[2]}, W={item[3]}, D={item[4]}")

print("\nSample 5 Unmasked Weights directly from Test_Masked:")
for item in unmasked_wts[:5]:
    print(f"  ID {item[0]} | {item[1]} -> Wt={item[2]}")
