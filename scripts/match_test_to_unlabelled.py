import pandas as pd
import re

test_df = pd.read_csv("Test_Masked.csv")
unlabelled_df = pd.read_csv("unlabelled_data.csv")

print("Checking matches between Test_Masked and unlabelled_data:")

# 1. Exact name match
test_names = set(test_df["Product Name"].dropna().str.lower().str.strip())
unlabelled_names = set(unlabelled_df["Product Name"].dropna().str.lower().str.strip())
exact_name_overlap = test_names.intersection(unlabelled_names)
print(f"Exact Product Name matches: {len(exact_name_overlap)}")

# 2. Base ID match (e.g. if record_id is 9 digits, e.g. 123456001 -> base 123456)
def get_base_id(rid):
    s = str(rid).strip()
    if len(s) == 9 and s.endswith(('001', '002', '003', '004', '005', '006', '007', '008', '009', '010', '011', '012', '013', '014', '015')):
        return s[:6]
    return s

test_bases = {get_base_id(r["record_id"]): r["record_id"] for idx, r in test_df.iterrows()}
unlabelled_bases = {get_base_id(r["record_id"]): r["record_id"] for idx, r in unlabelled_df.iterrows()}

base_overlap = set(test_bases.keys()).intersection(set(unlabelled_bases.keys()))
print(f"Base ID matches (shared parent product): {len(base_overlap)}")

# Let's show sample base matches
print("\nSample base ID matches:")
count = 0
for b in list(base_overlap)[:10]:
    t_id = test_bases[b]
    u_id = unlabelled_bases[b]
    t_row = test_df[test_df["record_id"] == t_id].iloc[0]
    u_row = unlabelled_df[unlabelled_df["record_id"] == u_id].iloc[0]
    print(f"Base {b}:")
    print(f"  Test ({t_id}): '{t_row['Product Name']}' | Brand: {t_row['T_BRAND']}")
    print(f"  Unlabelled ({u_id}): '{u_row['Product Name']}' | Brand: {u_row['T_BRAND']}")
