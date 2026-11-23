import pandas as pd
import json
import re

v5 = pd.read_csv("submissions/submission_v5_cross_catalog_crlf_bom.csv")
test = pd.read_csv("Test_Masked.csv")
unlab = pd.read_csv("unlabelled_data.csv")

def get_base_id(rid):
    s = str(rid).strip()
    return s[:6] if len(s) == 9 else s

test['base_id'] = test['record_id'].apply(get_base_id)
unlab['base_id'] = unlab['record_id'].apply(get_base_id)

unlab_by_base = {}
for _, row in unlab.iterrows():
    b = row['base_id']
    if b not in unlab_by_base:
        unlab_by_base[b] = []
    unlab_by_base[b].append(row)

can_add_other_specs = 0
can_add_flavour = 0
can_add_shade = 0

for _, t_row in test.iterrows():
    aid = t_row['record_id']
    base_id = t_row['base_id']
    dnp = json.loads(t_row.get('do_not_predict_fields', '[]'))
    
    v5_row = v5[v5['article_id'] == aid].iloc[0]
    specs = json.loads(v5_row['product_specifications'])
    variants = json.loads(v5_row['variant_attributes'])
    
    if base_id in unlab_by_base:
        for s in unlab_by_base[base_id]:
            raw_spec = s.get('Specifications')
            if pd.notna(raw_spec) and '<table>' in str(raw_spec):
                pairs = re.findall(r'<tr>\s*<td>(.*?)<\/td>\s*<td>(.*?)<\/td>\s*<\/tr>', str(raw_spec), re.I)
                table_map = {k.strip().lower(): v.strip() for k, v in pairs}
                
                # Check flavour
                if 'flavour' in table_map and not variants.get('flavour'):
                    if 'variant_attributes' not in dnp:
                        can_add_flavour += 1
                        
                # Check shade
                if 'shade' in table_map and not variants.get('shade'):
                    if 'variant_attributes' not in dnp:
                        can_add_shade += 1
                        
                # Check other specs
                for ok in ['recyclable packaging', 'preparation state', 'finish']:
                    if ok in table_map:
                        cur_other = {item.get('attribute', '').lower(): item.get('value') for item in specs.get('other', [])}
                        if ok not in cur_other:
                            can_add_other_specs += 1

print(f"Potential genuine parent sister additions:")
print(f"  Flavours: {can_add_flavour}")
print(f"  Shades: {can_add_shade}")
print(f"  Other Specs: {can_add_other_specs}")
