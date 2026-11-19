import json
import pandas as pd

with open("submission_format.json") as f:
    fmt = json.load(f)

sample = pd.read_csv("SampleSubmission.csv")
sub = pd.read_csv("submissions/submission_bulletproof.csv")

print("1. Column match:")
print("  Sample cols:", list(sample.columns))
print("  Sub cols:   ", list(sub.columns))
print("  Equal?      ", list(sample.columns) == list(sub.columns))

print("\n2. Row count match:")
print("  Sample rows:", len(sample))
print("  Sub rows:   ", len(sub))

print("\n3. ID alignment:")
print("  Sample IDs == Sub IDs?", (sample["article_id"].astype(int) == sub["article_id"].astype(int)).all())
print("  Sample first 5 IDs:", sample["article_id"].astype(int).head().tolist())
print("  Sub first 5 IDs:   ", sub["article_id"].astype(int).head().tolist())

print("\n4. Encoding and newlines:")
with open("submissions/submission_bulletproof.csv", "rb") as f:
    raw = f.read()
print("  Has CR (\\r)?", b"\r" in raw)
print("  Total newline count:", raw.count(b"\n"))
print("  Physical lines:", len(raw.split(b"\n")))
