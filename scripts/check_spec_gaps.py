import pandas as pd
import json

df = pd.read_csv("submissions/submission_safe_structured_crlf_bom.csv")
pkg_empty = 0
app_empty = 0
pz_empty = 0
total = len(df)

for idx, row in df.iterrows():
    ps = json.loads(row["product_specifications"])
    if not ps.get("packaging_type"):
        pkg_empty += 1
    if not ps.get("application_area"):
        app_empty += 1
    if not ps.get("pack_size", {}).get("value"):
        pz_empty += 1

print(f"Total rows: {total}")
print(f"Empty packaging_type: {pkg_empty}")
print(f"Empty application_area: {app_empty}")
print(f"Empty pack_size value: {pz_empty}")
