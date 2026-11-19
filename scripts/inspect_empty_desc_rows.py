import pandas as pd

df = pd.read_csv('submissions/submission_rank_jumper_crlf_bom.csv').set_index('article_id')
test_df = pd.read_csv('Test_Masked.csv')
test_df['record_id'] = test_df['record_id'].astype(int)
test_df = test_df.set_index('record_id')

empty_short = df[df['short_description'].isna() | (df['short_description'].astype(str).str.strip() == '')]
print(f"Empty short description rows: {len(empty_short)}")

for aid in list(empty_short.index)[:10]:
    t_row = test_df.loc[aid]
    print(f"\nID {aid}:")
    print(f"  product_name: {t_row.get('Product Name')}")
    print(f"  category: {t_row.get('T_CATEGORY')} / brand: {t_row.get('T_BRAND')}")
    print(f"  raw short: {t_row.get('Short Description')}")
    print(f"  raw long: {t_row.get('Product Description')}")
    print(f"  do_not_predict: {t_row.get('do_not_predict_fields')}")
