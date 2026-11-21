import pandas as pd
import json
import re

test_df = pd.read_csv("Test_Masked.csv")
v3_df = pd.read_csv("submissions/submission_v3_enhanced_crlf_bom.csv").set_index("article_id")

print("Checking unmasked weights in Test_Masked:")
count = 0
for idx, row in test_df.iterrows():
    specs = str(row.get("Specifications", ""))
    aid = int(row["record_id"])
    if "weight" in specs.lower():
        rows = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", specs)
        for k, v in rows:
            if "weight" in k.lower() and v.strip() != "[MASKED]":
                count += 1
                cur_v3 = v3_df.loc[aid, "weight"] if aid in v3_df.index else "N/A"
                print(f"Article {aid}: '{k}' = '{v}' | V3 currently: {cur_v3}")
print(f"Total unmasked weight rows found: {count}")
