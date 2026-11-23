import pandas as pd
import json

unlab = pd.read_csv("unlabelled_data.csv")
print("Total unlabelled rows:", len(unlab))

has_specs = unlab['Specifications'].dropna()
print(f"Unlabelled rows with non-null Specifications: {len(has_specs)}")

# Inspect 5 sample specifications from unlabelled_data
print("\nSample specifications from unlabelled_data:")
for i, s in enumerate(has_specs[:5]):
    print(f"\n--- Sample {i+1} ---")
    print(s[:300])
