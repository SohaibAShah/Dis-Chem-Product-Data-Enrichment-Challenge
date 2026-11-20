import pandas as pd
import json
import re

test_df = pd.read_csv('Test_Masked.csv')
test_df['record_id'] = test_df['record_id'].astype(int)
test_df = test_df.set_index('record_id')

cur_sub = pd.read_csv('submissions/submission_v3_enhanced_crlf_bom.csv').set_index('article_id')

html_pack_sizes = []
for aid in cur_sub.index:
    cur_spec = json.loads(cur_sub.loc[aid, 'product_specifications'])
    cur_pz = cur_spec.get('pack_size', {})
    if not cur_pz.get('value'): # empty
        t_row = test_df.loc[aid]
        raw_specs = str(t_row.get('Specifications', ''))
        if 'Pack Size' in raw_specs:
            m = re.search(r'<td>Pack Size</td><td>(.*?)</td>', raw_specs, re.I)
            if m:
                val = m.group(1).strip()
                if val and val != '[MASKED]':
                    html_pack_sizes.append((aid, str(t_row.get('Product Name')), val))

print(f"Products with unmasked Pack Size in HTML table currently empty: {len(html_pack_sizes)}")
for it in html_pack_sizes[:10]:
    print(" ", it)
