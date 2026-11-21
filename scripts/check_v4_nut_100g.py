import pandas as pd
import json

df_v4 = pd.read_csv("submissions/submission_v4_masterpiece_crlf_bom.csv")
nut_100g_count = 0
for idx, r in df_v4.iterrows():
    nut = json.loads(r["nutritional_information"])
    if nut.get("per_100g"):
        nut_100g_count += 1
print(f"Total rows in V4 with non-empty per_100g: {nut_100g_count}")
