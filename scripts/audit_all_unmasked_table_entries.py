import pandas as pd
import json
import re

test_df = pd.read_csv('Test_Masked.csv')
test_df['record_id'] = test_df['record_id'].astype(int)
test_df = test_df.set_index('record_id')

cur_sub = pd.read_csv('submissions/submission_v3_enhanced_crlf_bom.csv').set_index('article_id')

unmasked_specs_found = []

for aid in cur_sub.index:
    t_row = test_df.loc[aid]
    raw_specs = str(t_row.get('Specifications', ''))
    if pd.notna(raw_specs) and '<table>' in raw_specs:
        # Extract all table rows
        rows = re.findall(r'<tr><td>(.*?)</td><td>(.*?)</td></tr>', raw_specs)
        for k, v in rows:
            k_clean = k.strip()
            v_clean = v.strip()
            if v_clean and v_clean != '[MASKED]':
                unmasked_specs_found.append((aid, k_clean, v_clean))

print(f"Total unmasked table entries across all test products: {len(unmasked_specs_found)}")
attr_counts = {}
for aid, k, v in unmasked_specs_found:
    attr_counts[k] = attr_counts.get(k, 0) + 1

for k, count in sorted(attr_counts.items(), key=lambda x: x[1], reverse=True):
    print(f"  {k}: {count} unmasked values")
