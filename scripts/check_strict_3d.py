import pandas as pd
import json

df = pd.read_csv("submissions/submission_bulletproof.csv")
test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")

valid_3d = []
for idx, row in df.iterrows():
    d_str = row["dimensions"]
    art_id = row["article_id"]
    if pd.notna(d_str) and d_str:
        try:
            d = json.loads(d_str)
            h = str(d.get("height", "")).strip()
            w = str(d.get("width", "")).strip()
            dp = str(d.get("depth", "")).strip()
            u = str(d.get("unit", "")).strip()
            pname = test_df.loc[art_id, "Product Name"] if art_id in test_df.index else ""
            if h and w and dp and u:
                valid_3d.append((art_id, pname, h, w, dp, u))
        except:
            pass

print("Strict 3-Axis dimensions count:", len(valid_3d))
print("Sample (first 10):")
for v in valid_3d[:10]:
    print(" ", v)
