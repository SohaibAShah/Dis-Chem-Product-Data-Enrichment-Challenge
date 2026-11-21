import pandas as pd
import json

df_v3 = pd.read_csv("submissions/submission_v3_enhanced_crlf_bom.csv")
prep_count = 0
for idx, row in df_v3.iterrows():
    specs = json.loads(row["product_specifications"])
    other = specs.get("other", [])
    for it in other:
        if it.get("attribute") == "preparation_state":
            prep_count += 1
print(f"Total preparation_state in V3: {prep_count}")
