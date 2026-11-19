import pandas as pd
import json

test_df = pd.read_csv('Test_Masked.csv')
print("Columns in Test_Masked:", test_df.columns.tolist())
test_df['record_id'] = test_df['record_id'].astype(int)
test_df = test_df.set_index('record_id')

for aid in [329813001, 390424002, 472618, 472630, 228635002, 472378, 214531, 7395]:
    if aid in test_df.index:
        row = test_df.loc[aid]
        print(f"\nID {aid}:")
        print(f"  product_name: {row.get('Product Name')}")
        print(f"  category: {row.get('T_CATEGORY')} / dept: {row.get('T_DEPARTMENT')} / brand: {row.get('T_BRAND')}")
        print(f"  do_not_predict: {row.get('do_not_predict_fields')}")
        print(f"  raw Specs: {row.get('Specifications')}")
