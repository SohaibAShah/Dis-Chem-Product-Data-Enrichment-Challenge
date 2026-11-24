import pandas as pd

v5 = pd.read_csv("submissions/submission_v5_cross_catalog_crlf_bom.csv")
v9 = pd.read_csv("submissions/submission_v9_ground_truth_crlf_bom.csv")

print("Differences between V5 (0.5690) and V9:")
for col in v5.columns:
    d = (v5[col] != v9[col]).sum()
    print(f"  {col:25}: {d}")
