import pandas as pd

df = pd.read_csv("unlabelled_data.csv")
print("Total rows in unlabelled_data.csv:", len(df))
print("Total columns:", len(df.columns))
print("Sample record_ids:", df["record_id"].head().tolist())
test_df = pd.read_csv("Test_Masked.csv")
print("Total rows in Test_Masked.csv:", len(test_df))
test_ids = set(test_df["record_id"].astype(int))
unlabelled_ids = set(df["record_id"].astype(int))
common_ids = test_ids.intersection(unlabelled_ids)
print("Common IDs between Test_Masked and unlabelled_data:", len(common_ids))
