import pandas as pd
import json
import re

test_df = pd.read_csv('Test_Masked.csv')
test_df['record_id'] = test_df['record_id'].astype(int)
test_df = test_df.set_index('record_id')

cur_sub = pd.read_csv('submissions/submission_v2_text_enhanced_crlf_bom.csv').set_index('article_id')

weight_candidates = []
for aid in cur_sub.index:
    cur_wt = json.loads(cur_sub.loc[aid, 'weight'])
    if not cur_wt.get('value'): # empty
        t_row = test_df.loc[aid]
        p_name = str(t_row.get('Product Name', ''))
        
        # Check if grams or kg is explicitly in the product name
        # e.g. 500g, 250g, 1kg, 2kg, 800g
        m = re.search(r'\b(\d+(?:\.\d+)?)\s*(kg|g)\b', p_name, re.I)
        if m:
            val, unit = m.group(1), m.group(2).lower()
            # Physical sanity checks
            fval = float(val)
            if unit == 'kg' and 0.05 <= fval <= 15.0:
                weight_candidates.append((aid, p_name, val, 'kg'))
            elif unit == 'g' and 5.0 <= fval <= 5000.0:
                weight_candidates.append((aid, p_name, val, 'g'))

print(f"Products with explicit weight in Product Name currently empty: {len(weight_candidates)}")
for it in weight_candidates[:10]:
    print(" ", it)
