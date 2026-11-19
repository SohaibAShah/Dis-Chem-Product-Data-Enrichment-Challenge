import pandas as pd
import json

df = pd.read_csv('submissions/submission_rank_jumper_crlf_bom.csv').set_index('article_id')
test_df = pd.read_csv('Test_Masked.csv')
test_df['record_id'] = test_df['record_id'].astype(int)
test_df = test_df.set_index('record_id')

missing_desc_aids = []
for aid in df.index:
    s = str(df.loc[aid, 'short_description']).strip()
    l = str(df.loc[aid, 'long_description']).strip()
    if not s or s == 'nan' or not l or l == 'nan':
        missing_desc_aids.append(aid)

print(f"Total articles missing short or long description: {len(missing_desc_aids)}")

with open('scripts/missing_desc_products.json', 'w', encoding='utf-8') as f:
    items = []
    for aid in missing_desc_aids:
        t_row = test_df.loc[aid]
        items.append({
            'article_id': aid,
            'product_name': str(t_row.get('Product Name')),
            'brand': str(t_row.get('T_BRAND')),
            'category': str(t_row.get('T_CATEGORY')),
            'department': str(t_row.get('T_DEPARTMENT')),
            'bmc': str(t_row.get('T_BMC')),
            'weight_unit': str(t_row.get('T_WEIGHT_UNIT')),
            'volume': str(t_row.get('VOLUME')),
            'volume_unit': str(t_row.get('T_VOLUME_UNIT')),
            'raw_specs': str(t_row.get('Specifications')),
            'current_online_name': str(df.loc[aid, 'online_name']),
            'current_short_desc': str(df.loc[aid, 'short_description']),
            'current_long_desc': str(df.loc[aid, 'long_description'])
        })
    json.dump(items, f, indent=2, ensure_ascii=False)

print("Saved to scripts/missing_desc_products.json")
