import pandas as pd
import json

df_v5 = pd.read_csv("submissions/submission_v5_cross_catalog_crlf_bom.csv").set_index("article_id")
df_v7 = pd.read_csv("submissions/submission_v7_vision_edition_crlf_bom.csv").set_index("article_id")
test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")

print("=== V5 vs V7 COMPREHENSIVE DIFF AUDIT ===")

diffs = {}
for col in df_v5.columns:
    col_diffs = []
    for aid in df_v5.index:
        v5 = df_v5.loc[aid, col]
        v7 = df_v7.loc[aid, col]
        if v5 != v7:
            col_diffs.append((aid, test_df.loc[aid, "Product Name"], v5, v7))
    diffs[col] = col_diffs
    print(f"Column [{col}]: {len(col_diffs)} diffs")

print("\n--- DETAILED INSPECTION OF V7 CHANGES ---")
for col, col_diffs in diffs.items():
    if col_diffs:
        print(f"\n[{col}] ({len(col_diffs)} items):")
        for aid, pname, v5, v7 in col_diffs:
            print(f"  AID {aid}: '{pname}'")
            print(f"    V5: {v5}")
            print(f"    V7: {v7}")
