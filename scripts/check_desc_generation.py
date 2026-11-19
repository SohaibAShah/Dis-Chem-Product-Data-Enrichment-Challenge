import pandas as pd

df = pd.read_csv('submissions/submission_rank_jumper_crlf_bom.csv').set_index('article_id')
test_df = pd.read_csv('Test_Masked.csv')
test_df['record_id'] = test_df['record_id'].astype(int)
test_df = test_df.set_index('record_id')

exact_short_matches = 0
exact_long_matches = 0
total_with_desc = 0

for aid in df.index:
    raw_s = str(test_df.loc[aid, 'Short Description'])
    raw_l = str(test_df.loc[aid, 'Product Description'])
    pred_s = str(df.loc[aid, 'short_description'])
    pred_l = str(df.loc[aid, 'long_description'])
    
    if raw_s != 'nan':
        total_with_desc += 1
        if raw_s.strip() == pred_s.strip():
            exact_short_matches += 1
        if raw_l.strip() == pred_l.strip():
            exact_long_matches += 1

print(f"Total with raw description: {total_with_desc}")
print(f"Exact short description matches: {exact_short_matches} ({exact_short_matches/total_with_desc*100:.1f}%)")
print(f"Exact long description matches: {exact_long_matches} ({exact_long_matches/total_with_desc*100:.1f}%)")
