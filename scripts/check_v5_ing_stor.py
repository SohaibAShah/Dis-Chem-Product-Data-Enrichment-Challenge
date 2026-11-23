import pandas as pd
import json

df_v5 = pd.read_csv("submissions/submission_v5_cross_catalog_crlf_bom.csv")
v5_ing = df_v5['ingredient_information'].apply(json.loads)
print(f"V5 filled ingredient_information count: {sum(1 for i in v5_ing if i)}")

v5_stor = df_v5['storage_instructions'].apply(json.loads)
print(f"V5 filled storage_instructions count: {sum(1 for s in v5_stor if s)}")
