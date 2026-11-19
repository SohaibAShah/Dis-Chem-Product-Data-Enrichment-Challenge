import pandas as pd
import json

df_good = pd.read_csv("submissions/submission_rank_jumper_crlf_bom.csv").set_index("article_id")
df_bad = pd.read_csv("submissions/submission_top10_master_crlf_bom.csv").set_index("article_id")

print("Checking differences between Good (0.5347) and Bad (crashed)...")

for col in df_good.columns:
    diff_count = 0
    sample_diffs = []
    for art_id in df_good.index:
        v_good = str(df_good.loc[art_id, col])
        v_bad = str(df_bad.loc[art_id, col])
        if v_good != v_bad:
            diff_count += 1
            if len(sample_diffs) < 3:
                sample_diffs.append((art_id, "GOOD:", v_good[:80], "BAD:", v_bad[:80]))
    print(f"\nColumn '{col}': {diff_count} rows changed")
    for s in sample_diffs:
        print("  ", s)
