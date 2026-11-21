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

test_df["base_id"] = test_df["record_id"].apply(get_base_id)
unlabelled_df["base_id"] = unlabelled_df["record_id"].apply(get_base_id)

unlabelled_base_map = {}
for idx, r in unlabelled_df.iterrows():
    b = r["base_id"]
    unlabelled_base_map.setdefault(b, []).append(r)

print("Auditing Sister Product Enrichment Potentials for V5:")

enrichable = {
    "packaging_type": [],
    "packaging_material": [],
    "application_area": [],
    "recyclable_packaging": [],
    "certifications": [],
    "preparation_state": [],
    "nutritional_info": []
}

for idx, t_row in test_df.iterrows():
    aid = int(t_row["record_id"])
    b = t_row["base_id"]
    if b not in unlabelled_base_map:
        continue
    
    cur_specs = json.loads(v4_df.loc[aid, "product_specifications"])
    cur_nut = json.loads(v4_df.loc[aid, "nutritional_information"])
    cur_other = cur_specs.get("other", [])
    dnp = str(t_row.get("do_not_predict_fields", ""))
    
    u_list = unlabelled_base_map[b]
    
    for u in u_list:
        specs_str = str(u.get("Specifications", ""))
        if pd.notna(specs_str) and "<table>" in specs_str:
            rows = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", specs_str)
            u_dict = {k.strip().lower(): v.strip() for k, v in rows if v.strip() and v.strip() != "[MASKED]"}
            
            # 1. Packaging type
            if not cur_specs.get("packaging_type") and "packaging type" in u_dict:
                pkg_val = u_dict["packaging type"]
                if pkg_val and pkg_val.lower() != "nan":
                    enrichable["packaging_type"].append((aid, t_row["Product Name"], pkg_val))
                    break
            
            # 2. Packaging material
            if not cur_specs.get("packaging_material") and "packaging material" in u_dict:
                mat_val = u_dict["packaging material"]
                enrichable["packaging_material"].append((aid, t_row["Product Name"], mat_val))
                break
                
            # 3. Application area
            if not cur_specs.get("application_area") and "application area" in u_dict:
                app_val = u_dict["application area"]
                enrichable["application_area"].append((aid, t_row["Product Name"], app_val))
                break
                
            # 4. Recyclable packaging
            if u_dict.get("recyclable packaging", "").lower() == "yes":
                if not any(o.get("attribute") == "recyclable_packaging" for o in cur_other):
                    enrichable["recyclable_packaging"].append((aid, t_row["Product Name"]))
                    break
                    
            # 5. Certifications
            if "certifications" in u_dict:
                cert_val = u_dict["certifications"]
                cur_certs = {o.get("value", "").lower() for o in cur_other if o.get("attribute") == "certification"}
                if not cur_certs:
                    enrichable["certifications"].append((aid, t_row["Product Name"], cert_val))
                    break

for k, items in enrichable.items():
    print(f"Can enrich {k}: {len(items)} test products")
    for it in items[:3]:
        print(f"  Sample: AID {it[0]}: '{it[1]}' -> {it[2] if len(it) > 2 else 'Yes'}")
