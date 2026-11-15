import pandas as pd

sample_df = pd.read_csv("SampleSubmission.csv")
test_df = pd.read_csv("Test_Masked.csv")
base_df = pd.read_csv("submissions/baseline_submission.csv")

print("SampleSubmission IDs (first 10):", sample_df["article_id"].head(10).tolist())
print("Test_Masked IDs (first 10):    ", test_df["record_id"].head(10).tolist())
print("baseline_submission IDs (first 10):", base_df["article_id"].head(10).tolist())

print("\nAre SampleSubmission and Test_Masked IDs identical in order?")
print(sample_df["article_id"].tolist() == test_df["record_id"].tolist())

print("\nAre SampleSubmission and baseline_submission IDs identical in order?")
print(sample_df["article_id"].tolist() == base_df["article_id"].tolist())

print("\nSampleSubmission total length:", len(sample_df))
print("Test_Masked total length:     ", len(test_df))
print("baseline_submission total length:", len(base_df))
