import pandas as pd
import re
import json

test = pd.read_csv("Test_Masked.csv")
v5 = pd.read_csv("submissions/submission_v5_cross_catalog_crlf_bom.csv")

weights_in_name = 0
weights_in_unmasked_specs = 0

sample_extracts = []

for idx, row in test.iterrows():
    pname = str(row.get('Product Name', ''))
    v5_wt = json.loads(v5.at[idx, 'weight'])
    
    # Check if name has weight (e.g. 250g, 100ml, 1kg, 500 mg)
    m = re.search(r'\b(\d+(?:\.\d+)?)\s*(g|kg|mg|ml|l)\b', pname, re.I)
    if m:
        val, unit = m.group(1), m.group(2).lower()
        weights_in_name += 1
        if not v5_wt.get('value'):
            if len(sample_extracts) < 10:
                sample_extracts.append((row['record_id'], pname, val, unit, v5_wt))

print(f"Products with weight/volume in Product Name: {weights_in_name} / {len(test)}")
print("Sample products with weight in Name but empty in V5:")
for item in sample_extracts:
    print(f"  ID {item[0]} | Name: {item[1]} | Found: {item[2]} {item[3]} | V5: {item[4]}")
