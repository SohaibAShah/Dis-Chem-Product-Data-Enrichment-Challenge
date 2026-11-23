import pandas as pd
import json

df_v5 = pd.read_csv("submissions/submission_v5_cross_catalog_crlf_bom.csv")
v4 = pd.read_csv("submissions/submission_v4_masterpiece_crlf_bom.csv")

diffs = {}
for col in df_v5.columns:
    d = (df_v5[col] != v4[col]).sum()
    diffs[col] = d

print("Differences between V4 (0.5685) and V5 (0.5690):")
for col, cnt in diffs.items():
    print(f"  {col}: {cnt}")
