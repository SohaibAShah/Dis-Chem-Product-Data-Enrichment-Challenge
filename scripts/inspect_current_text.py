import pandas as pd
import json

df = pd.read_csv('submissions/submission_rank_jumper_crlf_bom.csv').set_index('article_id')
test_df = pd.read_csv('Test_Masked.csv')
test_df['record_id'] = test_df['record_id'].astype(int)
test_df = test_df.set_index('record_id')

print("Inspecting current text vs raw inputs in rank jumper (0.5347)...")
for aid in list(df.index)[:5]:
    t_row = test_df.loc[aid]
    print(f"\n--- Article {aid} ---")
    print("Raw Product Name:", t_row.get('Product Name'))
    print("Raw Short Desc  :", str(t_row.get('Short Description'))[:100])
    print("Raw Long Desc   :", str(t_row.get('Product Description'))[:100])
    print("Pred online_name:", df.loc[aid, 'online_name'])
    print("Pred short_desc :", str(df.loc[aid, 'short_description'])[:100])
    print("Pred long_desc  :", str(df.loc[aid, 'long_description'])[:100])
