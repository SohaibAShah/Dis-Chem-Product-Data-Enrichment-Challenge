import pandas as pd
import re

test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")
for aid, row in test_df.iterrows():
    specs = str(row.get("Specifications", ""))
    if pd.notna(specs) and "<table>" in specs:
        rows = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", specs)
        for k, v in rows:
            if v != "[MASKED]" and "nutrient" in k.lower():
                print(f"AID {aid}: '{k}' = '{v}'")
