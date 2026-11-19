import json
import pandas as pd

df = pd.read_csv("submissions/submission_clean.csv")
test_df = pd.read_csv("Test_Masked.csv")

suspect_dims = []
for idx, row in df.iterrows():
    dim_str = row["dimensions"]
    if pd.notna(dim_str) and dim_str:
        try:
            dim = json.loads(dim_str)
            h, w, d, u = dim.get("height", ""), dim.get("width", ""), dim.get("depth", ""), dim.get("unit", "")
            # Check if volume or ml or weird units or only 1 axis exists
            axes = [x for x in [h, w, d] if str(x).strip()]
            if len(axes) == 1:
                suspect_dims.append((row["article_id"], row["online_name"], dim))
        except Exception:
            pass

print(f"Total rows with suspect/partial dimensions: {len(suspect_dims)} / {df['dimensions'].notna().sum()}")
print("Sample suspect dimensions:")
for s in suspect_dims[:10]:
    print(" ", s)
