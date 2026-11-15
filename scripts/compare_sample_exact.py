import pandas as pd
import csv

with open("SampleSubmission.csv", "rb") as f:
    sample_raw = f.read(1000)

print("Sample raw first 200 bytes:")
print(sample_raw[:200])

sample_df = pd.read_csv("SampleSubmission.csv")
print("\nSample columns:", sample_df.columns.tolist())
print("Sample dtypes:")
print(sample_df.dtypes)

print("\nSample first 5 rows:")
print(sample_df.head(5))

# Check line terminator
with open("SampleSubmission.csv", "r", encoding="utf-8-sig") as f:
    reader = csv.reader(f)
    sample_header = next(reader)
    sample_row1 = next(reader)
    print("CSV parsed header:", sample_header)
    print("CSV parsed row 1:", sample_row1)
