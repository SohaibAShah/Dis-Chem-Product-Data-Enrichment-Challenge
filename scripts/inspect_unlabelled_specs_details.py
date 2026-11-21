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

test_df["base_id"] = test_df["record_id"].apply(get_base_id)
unlabelled_df["base_id"] = unlabelled_df["record_id"].apply(get_base_id)

test_base_map = {}
for idx, r in test_df.iterrows():
    b = r["base_id"]
    test_base_map.setdefault(b, []).append(r)

unlabelled_base_map = {}
for idx, r in unlabelled_df.iterrows():
    b = r["base_id"]
    unlabelled_base_map.setdefault(b, []).append(r)

matched_bases = set(test_base_map.keys()).intersection(set(unlabelled_base_map.keys()))

extracted_attrs = {}
nut_samples = []

for b in matched_bases:
    t_rows = test_base_map[b]
    u_rows = unlabelled_base_map[b]
    for u in u_rows:
        specs = str(u.get("Specifications", ""))
        if pd.notna(specs) and "<table>" in specs:
            rows = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", specs)
            for k, v in rows:
                k_s = k.strip()
                v_s = v.strip()
                if v_s:
                    extracted_attrs[k_s] = extracted_attrs.get(k_s, 0) + 1
        nut = str(u.get("Nutritional Information", ""))
        if pd.notna(nut) and nut.strip() not in ["{}", "nan", ""]:
            try:
                nut_json = json.loads(nut)
                if nut_json:
                    nut_samples.append((b, t_rows[0]["Product Name"], nut_json))
            except:
                pass

print("Attributes found across unlabelled sister products:")
for k, count in sorted(extracted_attrs.items(), key=lambda x: x[1], reverse=True)[:30]:
    print(f"  {k}: {count}")

print(f"\nNutritional information samples found: {len(nut_samples)}")
for it in nut_samples[:3]:
    print(f"\nBase {it[0]}: {it[1]}")
    print(json.dumps(it[2], indent=2)[:300])
