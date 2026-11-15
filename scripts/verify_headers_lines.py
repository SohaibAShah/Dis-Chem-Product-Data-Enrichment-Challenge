import pandas as pd

sample = pd.read_csv("SampleSubmission.csv")
sub = pd.read_csv("submissions/submission_clean.csv")

print("Checking header equality:")
print("  sample:", sample.columns.tolist())
print("  sub:   ", sub.columns.tolist())
print("  Match?:", sample.columns.tolist() == sub.columns.tolist())

print("\nChecking ID equality:")
print("  sample first 5 IDs:", sample["article_id"].head(5).tolist())
print("  sub first 5 IDs:   ", sub["article_id"].head(5).tolist())
print("  sample last 5 IDs: ", sample["article_id"].tail(5).tolist())
print("  sub last 5 IDs:    ", sub["article_id"].tail(5).tolist())
print("  Match all 1157?:   ", sample["article_id"].tolist() == sub["article_id"].tolist())

# Check how empty cells look in CSV
with open("SampleSubmission.csv") as f:
    s_line2 = f.readlines()[1]
print("\nSample row 1 raw:", repr(s_line2))

with open("submissions/submission_clean.csv") as f:
    lines = f.readlines()
    print("Clean row 1 raw:", repr(lines[1][:120]))
    print(f"Total lines: {len(lines)}")
