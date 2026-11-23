import pandas as pd

v5 = pd.read_csv("submissions/submission_v5_cross_catalog_crlf_bom.csv")
v8 = pd.read_csv("submissions/submission_v8_pure_gold_crlf_bom.csv")

print("Differences between V5 (0.5690) and V8:")
for col in v5.columns:
    d = (v5[col] != v8[col]).sum()
    print(f"  {col}: {d}")
