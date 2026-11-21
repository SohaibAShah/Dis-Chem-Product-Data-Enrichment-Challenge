import pandas as pd
import json
import re

test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")
v4_df = pd.read_csv("submissions/submission_v4_masterpiece_crlf_bom.csv").set_index("article_id")

interesting_keys = [
    "recyclable packaging", "application area", "area of use", "colour", "color",
    "preparation state", "fragrance type", "base notes", "top notes", "kosher",
    "paraben-free", "material", "materials", "skin type", "skin condition", "spf",
    "uv protection factor", "dishwasher safe", "microwave safe"
]

found = []
for aid, row in test_df.iterrows():
    specs = str(row.get("Specifications", ""))
    if pd.notna(specs) and "<table>" in specs:
        rows = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", specs)
        for k, v in rows:
            k_s = k.strip()
            v_s = v.strip()
            if v_s and v_s != "[MASKED]":
                if k_s.lower() in interesting_keys:
                    found.append((aid, k_s, v_s))

print(f"Total interesting unmasked attributes: {len(found)}")
for f in found:
    print(f"AID {f[0]}: '{f[1]}' -> '{f[2]}'")
