import pandas as pd
import json

df_bad = pd.read_csv("submissions/submission_top10_master_crlf_bom.csv").set_index("article_id")
test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")

print("Auditing all 1157 product_specifications rows in Top10 Master...")
errors = 0
for art_id, row in df_bad.iterrows():
    try:
        ps = json.loads(row["product_specifications"])
        # Check keys
        for req in ["pack_size", "application_area", "packaging_type", "packaging_material", "other"]:
            if req not in ps:
                print(f"Missing key {req} in ID {art_id}")
                errors += 1
        pz = ps["pack_size"]
        if not isinstance(pz, dict) or "value" not in pz or "unit" not in pz:
            print(f"Bad pack_size in ID {art_id}: {pz}")
            errors += 1
        if not isinstance(ps["application_area"], list):
            print(f"Bad application_area in ID {art_id}: {ps['application_area']}")
            errors += 1
        if not isinstance(ps["packaging_type"], str):
            print(f"Bad packaging_type in ID {art_id}: {ps['packaging_type']}")
            errors += 1
        if not isinstance(ps["packaging_material"], list):
            print(f"Bad packaging_material in ID {art_id}: {ps['packaging_material']}")
            errors += 1
        if not isinstance(ps["other"], list):
            print(f"Bad other in ID {art_id}: {ps['other']}")
            errors += 1
    except Exception as e:
        print(f"JSON Error in ID {art_id}: {e}")
        errors += 1

print(f"Total schema errors in product_specifications: {errors}")
