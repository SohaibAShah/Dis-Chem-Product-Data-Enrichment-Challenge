import pandas as pd
import json

sample = pd.read_csv("SampleSubmission.csv")
print("Columns in SampleSubmission.csv:", list(sample.columns))
print(f"SampleSubmission rows: {len(sample)}")
print("\nFirst 5 rows of weight in SampleSubmission:")
for i in range(5):
    print(sample.iloc[i]['weight'])

print("\nFirst 5 rows of product_specifications in SampleSubmission:")
for i in range(5):
    print(sample.iloc[i]['product_specifications'])
