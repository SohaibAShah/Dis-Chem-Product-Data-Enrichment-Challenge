import pandas as pd
import json
import re

test_df = pd.read_csv("Test_Masked.csv")
unlabelled_df = pd.read_csv("unlabelled_data.csv")

def get_clean_stem(name):
    s = str(name).lower()
    s = re.sub(r'\b\d+(?:\.\d+)?\s*(?:ml|g|kg|l|piece|pack|s|pk|tablet|capsule|pc|cm|mm)\b', '', s, flags=re.I)
    s = re.sub(r'[\(\)\[\],\-\/]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

test_df["stem"] = test_df["Product Name"].apply(get_clean_stem)
unlabelled_df["stem"] = unlabelled_df["Product Name"].apply(get_clean_stem)

test_stem_map = {r["stem"]: r for idx, r in test_df.iterrows()}
unlabelled_stem_map = {r["stem"]: r for idx, r in unlabelled_df.iterrows()}

overlap = set(test_stem_map.keys()).intersection(set(unlabelled_stem_map.keys()))

print("Inspecting overlapping stems specifications:")
for st in list(overlap)[:15]:
    t = test_stem_map[st]
    u = unlabelled_stem_map[st]
    u_specs = str(u.get("Specifications", ""))
    if pd.notna(u_specs) and "<table>" in u_specs:
        print(f"\nStem: '{st}'")
        print(f"  Test ({t['record_id']}): {t['Product Name']}")
        print(f"  Unlabelled ({u['record_id']}): {u['Product Name']}")
        rows = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", u_specs)
        for k, v in rows:
            if v != "[MASKED]":
                print(f"    {k}: {v}")
