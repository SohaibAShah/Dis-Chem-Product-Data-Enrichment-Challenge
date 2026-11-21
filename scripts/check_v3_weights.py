import pandas as pd
import json

df_v3 = pd.read_csv("submissions/submission_v3_enhanced_crlf_bom.csv")
v3_weights = []
for idx, row in df_v3.iterrows():
    w = json.loads(row["weight"])
    if w.get("value"):
        v3_weights.append((row["article_id"], w))

print(f"Total non-empty weights in V3: {len(v3_weights)}")
print("Sample 20 weights in V3:")
for aid, w in v3_weights[:20]:
    print(f"  Aid {aid}: {w}")
