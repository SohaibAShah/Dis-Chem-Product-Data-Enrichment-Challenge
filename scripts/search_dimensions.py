import pandas as pd
import re
import json

test_df = pd.read_csv("Test_Masked.csv")
print("Total test records:", len(test_df))

# Search for explicit dimensions in product name, description, and specifications
dim_regex_3d = re.compile(r'(\d+(?:[.,]\d+)?)\s*(?:cm|mm|m)?\s*[xX*×]\s*(\d+(?:[.,]\d+)?)\s*(?:cm|mm|m)?\s*[xX*×]\s*(\d+(?:[.,]\d+)?)\s*(cm|mm|m)\b', re.IGNORECASE)
dim_regex_2d = re.compile(r'(\d+(?:[.,]\d+)?)\s*(?:cm|mm|m)?\s*[xX*×]\s*(\d+(?:[.,]\d+)?)\s*(cm|mm|m)\b', re.IGNORECASE)

found_3d = []
found_2d = []

for idx, row in test_df.iterrows():
    art_id = row["record_id"]
    pname = str(row.get("Product Name", ""))
    pdesc = str(row.get("Product Description", ""))
    pspec = str(row.get("Specifications", ""))
    full_text = f"{pname} {pdesc} {pspec}"
    
    # Check 3D
    m3 = dim_regex_3d.search(full_text)
    if m3:
        found_3d.append((art_id, pname, m3.groups()))
        continue
        
    # Check 2D
    m2 = dim_regex_2d.search(full_text)
    if m2:
        found_2d.append((art_id, pname, m2.groups()))

print(f"Explicit 3D dimensions found in text: {len(found_3d)}")
print("Sample 3D (first 5):")
for f in found_3d[:5]:
    print(" ", f)

print(f"\nExplicit 2D dimensions found in text: {len(found_2d)}")
print("Sample 2D (first 5):")
for f in found_2d[:5]:
    print(" ", f)
