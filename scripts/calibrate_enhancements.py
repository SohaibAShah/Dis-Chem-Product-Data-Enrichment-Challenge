import pandas as pd
import json
import re

test_df = pd.read_csv('Test_Masked.csv')
test_df['record_id'] = test_df['record_id'].astype(int)
test_df = test_df.set_index('record_id')

cur_sub = pd.read_csv('submissions/submission_v2_text_enhanced_crlf_bom.csv').set_index('article_id')

# 1. Inspect Weight candidates
weight_adds = []
for aid in cur_sub.index:
    cur_wt = json.loads(cur_sub.loc[aid, 'weight'])
    if not cur_wt.get('value'): # currently empty
        t_row = test_df.loc[aid]
        p_name = str(t_row.get('Product Name', ''))
        
        # Look for explicit mass: e.g. 500g, 250g, 1kg, 2kg, 800g, 100g, 150g
        # Exclude multi-pack multiplication like '2 x 100g' or '20 x 5g' to avoid ambiguity
        if ' x ' in p_name or ' X ' in p_name:
            continue
            
        m = re.search(r'\b(\d+(?:\.\d+)?)\s*(kg|g)\b', p_name, re.I)
        if m:
            val, unit = m.group(1), m.group(2).lower()
            fval = float(val)
            if unit == 'kg' and 0.05 <= fval <= 15.0:
                weight_adds.append((aid, p_name, str(round(fval, 3) if fval != int(fval) else int(fval)), 'kg'))
            elif unit == 'g' and 5.0 <= fval <= 5000.0:
                weight_adds.append((aid, p_name, str(round(fval, 1) if fval != int(fval) else int(fval)), 'g'))

print(f"Total safe, unambiguous Weight additions: {len(weight_adds)}")
with open('scripts/candidate_weights.txt', 'w', encoding='utf-8') as f:
    for item in weight_adds:
        f.write(f"ID {item[0]}: '{item[1]}' -> {item[2]} {item[3]}\n")

# 2. Inspect Variant candidates
variant_adds = []
for aid in cur_sub.index:
    cur_var = json.loads(cur_sub.loc[aid, 'variant_attributes'])
    is_empty = not any(cur_var.get(k) for k in ['shade', 'flavour', 'fragrance', 'other'])
    if is_empty:
        t_row = test_df.loc[aid]
        dnp = str(t_row.get('do_not_predict_fields', ''))
        if 'variant_attributes' not in dnp:
            p_name = str(t_row.get('Product Name', ''))
            
            # Common flavours in food, shakes, medicine
            m_flav = re.search(r'\b(vanilla|chocolate|strawberry|banana|orange|cherry|berry|mango|apple|peach|citrus|mint|caramel|blueberry)\b', p_name, re.I)
            # Common fragrances
            m_frag = re.search(r'\b(lavender|rose|jasmine|chamomile|eucalyptus|tea tree)\b', p_name, re.I)
            
            if m_flav:
                variant_adds.append((aid, p_name, "flavour", m_flav.group(1).title()))
            elif m_frag:
                variant_adds.append((aid, p_name, "fragrance", m_frag.group(1).title()))

print(f"Total safe Variant additions: {len(variant_adds)}")
with open('scripts/candidate_variants.txt', 'w', encoding='utf-8') as f:
    for item in variant_adds:
        f.write(f"ID {item[0]}: '{item[1]}' -> {item[2]}: [{item[3]}]\n")

# 3. Inspect Storage candidates from explicit text
storage_adds = []
for aid in cur_sub.index:
    cur_storage = json.loads(cur_sub.loc[aid, 'storage_instructions'])
    if not cur_storage:
        t_row = test_df.loc[aid]
        desc = f"{t_row.get('Short Description', '')} {t_row.get('Product Description', '')}"
        
        # Extract explicit storage sentences
        # Matches: "Store at or below 25°C...", "Store in a cool, dry place...", "Keep out of reach of children..."
        matches = []
        for sentence in re.split(r'[.\r\n]+', desc):
            s_clean = sentence.strip()
            if re.search(r'\b(store (at|below|in)|keep out of reach|refrigerate after|protect from (light|direct sunlight|moisture))\b', s_clean, re.I):
                if len(s_clean) <= 100 and s_clean not in matches:
                    matches.append(s_clean + ".")
        if matches:
            storage_adds.append((aid, str(t_row.get('Product Name', '')), matches[:2]))

print(f"Total safe Storage additions: {len(storage_adds)}")
with open('scripts/candidate_storage.txt', 'w', encoding='utf-8') as f:
    for item in storage_adds:
        f.write(f"ID {item[0]}: '{item[1]}' -> {item[2]}\n")
