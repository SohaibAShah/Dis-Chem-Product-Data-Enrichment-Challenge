import pandas as pd
import json

df = pd.read_csv("template.csv")
print("=== Ground Truth template.csv: Product Specifications ===")
for idx, row in df.iterrows():
    ps = json.loads(row["product_specifications"])
    pname = row["online_name"]
    pz = ps.get("pack_size")
    pt = ps.get("packaging_type")
    aa = ps.get("application_area")
    pm = ps.get("packaging_material")
    oth = ps.get("other")
    print(f"ID {row['article_id']} | {pname[:40]}")
    print(f"  pz={pz} | pt='{pt}' | aa={aa} | pm={pm} | oth={oth}")
