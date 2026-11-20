import pandas as pd
import json
import re

test_df = pd.read_csv('Test_Masked.csv')
test_df['record_id'] = test_df['record_id'].astype(int)
test_df = test_df.set_index('record_id')

cur_sub = pd.read_csv('submissions/submission_v3_enhanced_crlf_bom.csv').set_index('article_id')

ing_candidates = []

for aid in cur_sub.index:
    cur_ing = json.loads(cur_sub.loc[aid, 'ingredient_information'])
    if not cur_ing: # currently empty []
        t_row = test_df.loc[aid]
        dnp = str(t_row.get('do_not_predict_fields', ''))
        if 'ingredient_information' not in dnp:
            desc = f"{t_row.get('Short Description', '')} {t_row.get('Product Description', '')}"
            p_name = str(t_row.get('Product Name', ''))
            cat = str(t_row.get('T_CATEGORY', ''))
            dept = str(t_row.get('T_DEPARTMENT', ''))
            
            # Check for ingredient mentions
            # Pattern 1: Explicit ingredient headers
            m_header = re.search(r'(?:ingredients|contains|enriched with|formulated with|infused with|active ingredients?)\s*[:\-]?\s*([^.]+)', desc, re.I)
            if m_header:
                raw_extracted = m_header.group(1).strip()
                # split by comma, and
                parts = [p.strip() for p in re.split(r'[,;]|\band\b', raw_extracted) if p.strip()]
                clean_parts = []
                for p in parts:
                    # clean words
                    p_clean = re.sub(r'[\(\)]', '', p).strip()
                    # filter length
                    if 2 <= len(p_clean) <= 40 and not any(bad in p_clean.lower() for bad in ['help', 'skin', 'body', 'daily', 'formula', 'natural', 'soft', 'gentle']):
                        clean_parts.append(p_clean.capitalize())
                if len(clean_parts) >= 2:
                    ing_candidates.append((aid, p_name, clean_parts[:8]))

print(f"Products with extractable ingredients currently left empty: {len(ing_candidates)}")
for it in ing_candidates[:15]:
    print(f"ID {it[0]}: {it[1]} -> {it[2]}")
