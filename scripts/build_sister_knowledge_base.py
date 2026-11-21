import pandas as pd
import json
import re

test_df = pd.read_csv("Test_Masked.csv")
unlabelled_df = pd.read_csv("unlabelled_data.csv")

def get_base_id(rid):
    s = str(rid).strip()
    if len(s) == 9 and s.endswith(('001', '002', '003', '004', '005', '006', '007', '008', '009', '010', '011', '012', '013', '014', '015')):
        return s[:6]
    return s

def get_clean_stem(name):
    s = str(name).lower()
    s = re.sub(r'\b\d+(?:\.\d+)?\s*(?:ml|g|kg|l|piece|pack|s|pk|tablet|capsule|pc|cm|mm)\b', '', s, flags=re.I)
    s = re.sub(r'[\(\)\[\],\-\/]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

test_df["base_id"] = test_df["record_id"].apply(get_base_id)
unlabelled_df["base_id"] = unlabelled_df["record_id"].apply(get_base_id)

test_df["stem"] = test_df["Product Name"].apply(get_clean_stem)
unlabelled_df["stem"] = unlabelled_df["Product Name"].apply(get_clean_stem)

# Build lookup indices for unlabelled
unlabelled_by_base = {}
for idx, r in unlabelled_df.iterrows():
    b = r["base_id"]
    unlabelled_by_base.setdefault(b, []).append(r)

unlabelled_by_stem = {}
for idx, r in unlabelled_df.iterrows():
    st = r["stem"]
    unlabelled_by_stem.setdefault(st, []).append(r)

print("Matching Test products against Unlabelled Knowledge Base...")
matches = {} # aid -> list of unlabelled rows

for idx, t_row in test_df.iterrows():
    aid = int(t_row["record_id"])
    b = t_row["base_id"]
    st = t_row["stem"]
    
    cand_rows = []
    if b in unlabelled_by_base:
        cand_rows.extend(unlabelled_by_base[b])
    if st in unlabelled_by_stem:
        for u in unlabelled_by_stem[st]:
            if u["record_id"] not in [c["record_id"] for c in cand_rows]:
                cand_rows.append(u)
                
    if cand_rows:
        matches[aid] = cand_rows

print(f"Total Test products with verified sister products in unlabelled data: {len(matches)} / 1157")
