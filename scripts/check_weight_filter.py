import pandas as pd
import json

df = pd.read_csv("submissions/submission_bulletproof.csv")
test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")

from scripts.build_rank_jumping_submission import validate_weight

accepted = []
rejected = []
for idx, row in df.iterrows():
    w_str = row["weight"]
    art_id = row["article_id"]
    if pd.notna(w_str) and w_str:
        w = json.loads(w_str)
        pname = test_df.loc[art_id, "Product Name"] if art_id in test_df.index else ""
        v, u = validate_weight(w.get("value"), w.get("unit"), pname)
        if v and u:
            accepted.append((art_id, pname, v, u))
        else:
            rejected.append((art_id, pname, w.get("value"), w.get("unit")))

print("Accepted count:", len(accepted))
print("Sample accepted:", accepted[:5])
print("\nRejected count:", len(rejected))
print("Sample rejected (first 10):")
for r in rejected[:10]:
    print(" ", r)
