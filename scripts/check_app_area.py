import pandas as pd
import json

df_v3 = pd.read_csv("submissions/submission_v3_enhanced_crlf_bom.csv")
app_areas = []
for idx, row in df_v3.iterrows():
    specs = json.loads(row["product_specifications"])
    area = specs.get("application_area", [])
    if area:
        app_areas.append((row["article_id"], area))

print(f"Total non-empty application_area in V3: {len(app_areas)}")
for a in app_areas[:10]:
    print(" ", a)
