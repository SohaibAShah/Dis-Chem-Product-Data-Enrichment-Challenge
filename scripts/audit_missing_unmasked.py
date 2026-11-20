import pandas as pd
import json
import re

test_df = pd.read_csv('Test_Masked.csv')
test_df['record_id'] = test_df['record_id'].astype(int)
test_df = test_df.set_index('record_id')

cur_sub = pd.read_csv('submissions/submission_v3_enhanced_crlf_bom.csv').set_index('article_id')

missing_unmasked = []

for aid in cur_sub.index:
    t_row = test_df.loc[aid]
    raw_specs = str(t_row.get('Specifications', ''))
    if pd.notna(raw_specs) and '<table>' in raw_specs:
        rows = re.findall(r'<tr><td>(.*?)</td><td>(.*?)</td></tr>', raw_specs)
        spec_dict = json.loads(cur_sub.loc[aid, 'product_specifications'])
        wt_dict = json.loads(cur_sub.loc[aid, 'weight'])
        var_dict = json.loads(cur_sub.loc[aid, 'variant_attributes'])
        
        for k, v in rows:
            k_s = k.strip()
            v_s = v.strip()
            if v_s and v_s != '[MASKED]':
                # Check Pack Size
                if k_s.lower() == 'pack size':
                    if not spec_dict.get('pack_size', {}).get('value'):
                        missing_unmasked.append((aid, 'pack_size', v_s))
                # Check Packaging Type
                elif k_s.lower() == 'packaging type':
                    if not spec_dict.get('packaging_type'):
                        missing_unmasked.append((aid, 'packaging_type', v_s))
                # Check Packaging Material
                elif k_s.lower() == 'packaging material':
                    if not spec_dict.get('packaging_material'):
                        missing_unmasked.append((aid, 'packaging_material', v_s))
                # Check Weight
                elif k_s.lower() == 'weight':
                    if not wt_dict.get('value'):
                        missing_unmasked.append((aid, 'weight', v_s))
                # Check Flavour
                elif k_s.lower() == 'flavour':
                    if not var_dict.get('flavour'):
                        missing_unmasked.append((aid, 'flavour', v_s))
                # Check Certifications (goes to other in product_specifications)
                elif k_s.lower() == 'certifications':
                    cur_other = spec_dict.get('other', [])
                    if not any(o.get('attribute', '').lower() == 'certifications' for o in cur_other):
                        missing_unmasked.append((aid, 'certifications', v_s))

print(f"Total unmasked table values MISSING in our submission: {len(missing_unmasked)}")
counts_by_field = {}
for aid, f, v in missing_unmasked:
    counts_by_field[f] = counts_by_field.get(f, 0) + 1

for f, c in counts_by_field.items():
    print(f"  {f}: {c} unmasked values missing!")
    
print("\nSample 15 missing unmasked items:")
for it in missing_unmasked[:15]:
    print(" ", it)
