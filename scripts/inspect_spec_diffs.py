import pandas as pd
import json

df_good = pd.read_csv("submissions/submission_rank_jumper_crlf_bom.csv").set_index("article_id")
df_bad = pd.read_csv("submissions/submission_top10_master_crlf_bom.csv").set_index("article_id")

diffs = []
for art_id in df_good.index:
    vg = json.loads(df_good.loc[art_id, "product_specifications"])
    vb = json.loads(df_bad.loc[art_id, "product_specifications"])
    if vg != vb:
        diffs.append((art_id, vg, vb))

print(f"Total product_specifications diffs: {len(diffs)}")
for d in diffs[:10]:
    print(f"\nID {d[0]}:")
    print("  GOOD:", d[1])
    print("  BAD: ", d[2])
