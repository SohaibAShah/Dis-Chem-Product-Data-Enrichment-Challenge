import pandas as pd
import json

df_v4 = pd.read_csv("submissions/submission_v4_masterpiece_crlf_bom.csv")
df_v5 = pd.read_csv("submissions/submission_v5_cross_catalog_crlf_bom.csv")

print("=== V4 vs V5 COMPREHENSIVE DIFF AUDIT ===")
cols = list(df_v4.columns)

for c in cols:
    diff_count = 0
    sample_diffs = []
    for idx in range(len(df_v4)):
        val4 = df_v4.at[idx, c]
        val5 = df_v5.at[idx, c]
        if val4 != val5:
            diff_count += 1
            if len(sample_diffs) < 3:
                sample_diffs.append((df_v4.at[idx, "article_id"], val4, val5))
    print(f"\nColumn [{c}]: {diff_count} rows updated")
    for s in sample_diffs:
        print(f"  AID {s[0]}:")
        print(f"    V4: {str(s[1])[:100]}")
        print(f"    V5: {str(s[2])[:100]}")
