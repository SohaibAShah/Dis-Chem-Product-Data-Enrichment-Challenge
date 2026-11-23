import pandas as pd
import json

test = pd.read_csv("Test_Masked.csv")
v8 = pd.read_csv("submissions/submission_v8_pure_gold_crlf_bom.csv")

row = test[test['Product Name'].str.contains('Strawberry Sting', na=False, case=False)]
if not row.empty:
    aid = row.iloc[0]['record_id']
    v8_val = v8[v8['article_id'] == aid].iloc[0]['variant_attributes']
    print("Article ID:", aid)
    print("Product Name:", row.iloc[0]['Product Name'])
    print("V8 variant_attributes:", v8_val)
