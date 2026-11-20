import pandas as pd
import json
import re

test_df = pd.read_csv('Test_Masked.csv')
test_df['record_id'] = test_df['record_id'].astype(int)
test_df = test_df.set_index('record_id')

cur_sub = pd.read_csv('submissions/submission_v2_text_enhanced_crlf_bom.csv').set_index('article_id')

variant_candidates = []
for aid in cur_sub.index:
    cur_var = json.loads(cur_sub.loc[aid, 'variant_attributes'])
    is_empty = not any(cur_var.get(k) for k in ['shade', 'flavour', 'fragrance', 'other'])
    if is_empty:
        t_row = test_df.loc[aid]
        dnp = str(t_row.get('do_not_predict_fields', ''))
        if 'variant_attributes' not in dnp:
            p_name = str(t_row.get('Product Name', ''))
            
            # Check for flavour
            m_flav = re.search(r'\b(vanilla|chocolate|strawberry|banana|orange|cherry|berry|mango|apple|peach|citrus|mint|caramel|blueberry)\b', p_name, re.I)
            # Check for fragrance
            m_frag = re.search(r'\b(lavender|rose|vanilla|jasmine|chamomile|eucalyptus|tea tree)\b', p_name, re.I)
            
            if m_flav:
                variant_candidates.append((aid, p_name, "flavour", m_flav.group(1).title()))
            elif m_frag:
                variant_candidates.append((aid, p_name, "fragrance", m_frag.group(1).title()))

print(f"Products with explicit flavour/fragrance in Product Name currently empty: {len(variant_candidates)}")
for it in variant_candidates[:10]:
    print(" ", it)
