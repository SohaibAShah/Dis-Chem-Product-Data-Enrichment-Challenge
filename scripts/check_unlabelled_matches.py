import pandas as pd
import json

test_df = pd.read_csv('Test_Masked.csv')
unlabelled_df = pd.read_csv('unlabelled_data.csv')

print("Matching masked test products against unlabelled_data.csv...")

test_df['record_id'] = test_df['record_id'].astype(int)
masked_test = test_df[test_df['Short Description'].isna() & test_df['Product Description'].isna()]
print(f"Masked test products: {len(masked_test)}")

# 1. Exact match by Product Name
unlabelled_by_name = {}
for _, row in unlabelled_df.iterrows():
    pname = str(row['Product Name']).lower().strip()
    if pname not in unlabelled_by_name:
        unlabelled_by_name[pname] = row

exact_name_matches = 0
for _, row in masked_test.iterrows():
    pname = str(row['Product Name']).lower().strip()
    if pname in unlabelled_by_name:
        exact_name_matches += 1

print(f"Exact Product Name matches in unlabelled: {exact_name_matches}")

# 2. Check overlap by record_id
test_ids = set(test_df['record_id'])
unlab_ids = set(unlabelled_df['record_id'].astype(int))
print(f"Record ID overlap: {len(test_ids.intersection(unlab_ids))}")
