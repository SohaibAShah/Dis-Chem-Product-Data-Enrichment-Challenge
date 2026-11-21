import pandas as pd
import json
import re

test_df = pd.read_csv("Test_Masked.csv")
unlabelled_df = pd.read_csv("unlabelled_data.csv")
v4_df = pd.read_csv("submissions/submission_v4_masterpiece_crlf_bom.csv").set_index("article_id")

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

unlabelled_by_base = {}
for idx, r in unlabelled_df.iterrows():
    b = r["base_id"]
    unlabelled_by_base.setdefault(b, []).append(r)

unlabelled_by_stem = {}
for idx, r in unlabelled_df.iterrows():
    st = r["stem"]
    unlabelled_by_stem.setdefault(st, []).append(r)

extractions = {
    "packaging_type": {},
    "packaging_material": {},
    "recyclable_packaging": {},
    "certifications": {},
    "preparation_state": {},
    "finish": {},
    "application_area": {}
}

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
                
    if not cand_rows:
        continue

    cur_specs = json.loads(v4_df.loc[aid, "product_specifications"])
    cur_other = cur_specs.get("other", [])
    
    for u in cand_rows:
        specs_str = str(u.get("Specifications", ""))
        if pd.notna(specs_str) and "<table>" in specs_str:
            rows = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", specs_str)
            u_dict = {k.strip().lower(): v.strip() for k, v in rows if v.strip() and v.strip() != "[MASKED]"}
            
            # 1. Packaging type
            if not cur_specs.get("packaging_type") and "packaging type" in u_dict:
                pkg = u_dict["packaging type"]
                if pkg and pkg.lower() != "nan" and aid not in extractions["packaging_type"]:
                    extractions["packaging_type"][aid] = (t_row["Product Name"], pkg)
            
            # 2. Packaging material
            if not cur_specs.get("packaging_material") and "packaging material" in u_dict:
                mat = u_dict["packaging material"]
                if mat and aid not in extractions["packaging_material"]:
                    extractions["packaging_material"][aid] = (t_row["Product Name"], mat)

            # 3. Recyclable packaging
            if u_dict.get("recyclable packaging", "").lower() == "yes":
                if not any(o.get("attribute") == "recyclable_packaging" for o in cur_other):
                    if aid not in extractions["recyclable_packaging"]:
                        extractions["recyclable_packaging"][aid] = (t_row["Product Name"], "Yes")

            # 4. Certifications
            if "certifications" in u_dict:
                cert = u_dict["certifications"]
                cur_certs = {o.get("value", "").lower() for o in cur_other if o.get("attribute") == "certification"}
                if not cur_certs and aid not in extractions["certifications"]:
                    extractions["certifications"][aid] = (t_row["Product Name"], cert)

            # 5. Preparation state
            if "preparation state" in u_dict:
                prep = u_dict["preparation state"]
                if not any(o.get("attribute") == "preparation_state" for o in cur_other):
                    if aid not in extractions["preparation_state"]:
                        extractions["preparation_state"][aid] = (t_row["Product Name"], prep)

            # 6. Finish (for cosmetics)
            if "finish" in u_dict:
                fin = u_dict["finish"]
                if not any(o.get("attribute") == "finish" for o in cur_other):
                    if aid not in extractions["finish"]:
                        extractions["finish"][aid] = (t_row["Product Name"], fin)

            # 7. Application area
            app_val = u_dict.get("application area") or u_dict.get("area of use")
            if app_val and not cur_specs.get("application_area"):
                if aid not in extractions["application_area"]:
                    extractions["application_area"][aid] = (t_row["Product Name"], app_val)

print("=" * 60)
print("SISTER PRODUCT EXTRACTIONS SUMMARY:")
print("=" * 60)
for k, d in extractions.items():
    print(f"{k}: {len(d)} new products can be enriched!")
    for aid, (pname, val) in list(d.items())[:3]:
        print(f"  AID {aid}: '{pname}' -> '{val}'")
