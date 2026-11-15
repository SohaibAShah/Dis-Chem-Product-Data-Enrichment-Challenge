import pandas as pd

sample_df = pd.read_csv("SampleSubmission.csv")
test_df = pd.read_csv("Test_Masked.csv")

s_ids = set(sample_df["article_id"])
t_ids = set(test_df["record_id"])

print("Set difference (sample - test):", s_ids - t_ids)
print("Set difference (test - sample):", t_ids - s_ids)
print("Are the sets of IDs 100% identical?", s_ids == t_ids)
