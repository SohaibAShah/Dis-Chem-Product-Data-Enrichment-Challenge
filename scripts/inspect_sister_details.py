import pandas as pd
import json
import re

test_df = pd.read_csv("Test_Masked.csv")
unlabelled_df = pd.read_csv("unlabelled_data.csv")

def get_base_id(rid):
    s = str(rid).strip()
    if len(s) == 9 and s.endswith(('001', '002', '003', '004', '005', '006', '007', '008', '009', '010', '011', '012', '013', '014', '015')):
        return s[:6]
    return s

test_df["base_id"] = test_df["record_id"].apply(get_base_id)
unlabelled_df["base_id"] = unlabelled_df["record_id"].apply(get_base_id)

sample_bases = ["155988", "441800", "441909", "203435", "122315", "474779", "383086"]

for b in sample_bases:
    t_rows = test_df[test_df["base_id"] == b]
    u_rows = unlabelled_df[unlabelled_df["base_id"] == b]
    print(f"\n==================== BASE {b} ====================")
    print("Test product:", t_rows.iloc[0]["Product Name"])
    print("Test specs:", t_rows.iloc[0]["Specifications"])
    print("\nUnlabelled sister product:", u_rows.iloc[0]["Product Name"])
    print("Unlabelled specs:", u_rows.iloc[0]["Specifications"])
    print("Unlabelled nutrition:", u_rows.iloc[0]["Nutritional Information"])
