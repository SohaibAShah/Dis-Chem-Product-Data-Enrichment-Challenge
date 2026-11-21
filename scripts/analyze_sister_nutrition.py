import pandas as pd
import json

test_df = pd.read_csv("Test_Masked.csv")
unlabelled_df = pd.read_csv("unlabelled_data.csv")
v4_df = pd.read_csv("submissions/submission_v4_masterpiece_crlf_bom.csv").set_index("article_id")

def get_base_id(rid):
    s = str(rid).strip()
    if len(s) == 9 and s.endswith(('001', '002', '003', '004', '005', '006', '007', '008', '009', '010', '011', '012', '013', '014', '015')):
        return s[:6]
    return s

def get_clean_stem(name):
    import re
    s = str(name).lower()
    s = re.sub(r'\b\d+(?:\.\d+)?\s*(?:ml|g|kg|l|piece|pack|s|pk|tablet|capsule|pc|cm|mm)\b', '', s, flags=re.I)
    s = re.sub(r'[\(\)\[\],\-\/]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

test_df["base_id"] = test_df["record_id"].apply(get_base_id)
unlabelled_df["base_id"] = unlabelled_df["record_id"].apply(get_base_id)

test_df["stem"] = test_df["Product Name"].apply(get_clean_stem)
unlabelled_df["stem"] = unlabelled_df["Product Name"].apply(get_clean_stem)

unlabelled_by_base = {}
for idx, r in unlabelled_df.iterrows():
    b = r["base_id"]
    unlabelled_by_base.setdefault(b, []).append(r)

unlabelled_by_stem = {}
for idx, r in unlabelled_df.iterrows():
    st = r["stem"]
    unlabelled_by_stem.setdefault(st, []).append(r)

nut_enrichable = []

for idx, t_row in test_df.iterrows():
    aid = int(t_row["record_id"])
    b = t_row["base_id"]
    st = t_row["stem"]
    dnp = str(t_row.get("do_not_predict_fields", ""))
    if "nutritional_information" in dnp:
        continue
        
    cur_nut = json.loads(v4_df.loc[aid, "nutritional_information"])
    # If per_100g is currently empty
    if not cur_nut.get("per_100g"):
        cand_rows = []
        if b in unlabelled_by_base:
            cand_rows.extend(unlabelled_by_base[b])
        if st in unlabelled_by_stem:
            for u in unlabelled_by_stem[st]:
                if u["record_id"] not in [c["record_id"] for c in cand_rows]:
                    cand_rows.append(u)
        
        for u in cand_rows:
            raw_nut = str(u.get("Nutritional Information", ""))
            if pd.notna(raw_nut) and raw_nut.strip() not in ["{}", "nan", ""]:
                try:
                    parsed = json.loads(raw_nut)
                    if parsed and "nutrients" in parsed:
                        nut_enrichable.append((aid, t_row["Product Name"], u["Product Name"], parsed))
                        break
                except:
                    pass

print(f"Total test food products with sister nutritional information: {len(nut_enrichable)}")
for it in nut_enrichable[:5]:
    print(f"\nAID {it[0]}: {it[1]}")
    print(f"  Sister ({it[2]}) nutrients count: {len(it[3]['nutrients'])}")
    for nutrient, vals in list(it[3]['nutrients'].items())[:4]:
        print(f"    {nutrient}: per_100g={vals.get('per_100g')}, per_serving={vals.get('per_serving')}")
