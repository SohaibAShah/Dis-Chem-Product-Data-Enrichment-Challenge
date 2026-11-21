import pandas as pd
import json
import re

test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")
v4_df = pd.read_csv("submissions/submission_v4_masterpiece_crlf_bom.csv").set_index("article_id")

print("Auditing cosmetic shades and nutritionals:")
for aid, row in test_df.iterrows():
    specs = str(row.get("Specifications", ""))
    if pd.notna(specs) and "<table>" in specs:
        rows = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", specs)
        for k, v in rows:
            if v != "[MASKED]" and any(x in k.lower() for x in ["key ingredient", "contains", "sodium", "glutamine", "servings per"]):
                print(f"AID {aid}: '{k}' = '{v}'")
