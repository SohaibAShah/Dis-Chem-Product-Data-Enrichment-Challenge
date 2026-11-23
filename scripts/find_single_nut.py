import pandas as pd
import json

df_v5 = pd.read_csv("submissions/submission_v5_cross_catalog_crlf_bom.csv")
v5_nut = df_v5['nutritional_information'].apply(json.loads)
for i, n in enumerate(v5_nut):
    if n.get('per_100g') and not n.get('per_serving'):
        print(f"Row {i}, Article ID: {df_v5.at[i, 'article_id']}, Name: {df_v5.at[i, 'online_name']}")
        print(n)
