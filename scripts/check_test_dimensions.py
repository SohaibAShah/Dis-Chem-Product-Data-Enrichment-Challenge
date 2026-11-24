import pandas as pd
import re

test = pd.read_csv("Test_Masked.csv")
specs = test['Specifications'].dropna()

has_h = sum(1 for s in specs if 'height' in s.lower())
has_w = sum(1 for s in specs if 'width' in s.lower())
has_d = sum(1 for s in specs if 'depth' in s.lower())
has_wt = sum(1 for s in specs if 'weight' in s.lower())

print(f"Test_Masked rows with non-null Specifications: {len(specs)} / {len(test)}")
print(f"Test_Masked rows with Height in Specifications: {has_h}")
print(f"Test_Masked rows with Width in Specifications: {has_w}")
print(f"Test_Masked rows with Depth in Specifications: {has_d}")
print(f"Test_Masked rows with Weight in Specifications: {has_wt}")

# Sample table from Test_Masked
sample_tables = [s for s in specs if 'height' in s.lower()]
print(f"\nSample unmasked table from Test_Masked:")
if sample_tables:
    print(sample_tables[0][:300])
