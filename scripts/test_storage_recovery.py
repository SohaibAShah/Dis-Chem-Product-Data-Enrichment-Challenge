import pandas as pd
import re

test_df = pd.read_csv("Test_Masked.csv")
storage_patterns = [
    re.compile(r'(?:storage|store)\s*[:\-]?\s*([^.\n]+(?:at or below 25[°\s]*c|in a cool[,\s]+dry place|away from direct sunlight|out of reach of children|refrigerated)[^.\n]*)', re.IGNORECASE),
    re.compile(r'(store\s+(?:at or below\s+25\s*°?\s*c|in a cool[,\s]+dry place|in a refrigerator|below\s+30\s*°?\s*c)[^.\n]*)', re.IGNORECASE),
    re.compile(r'(keep\s+(?:refrigerated|out of reach of children|in a cool[,\s]+dry place)[^.\n]*)', re.IGNORECASE)
]

found = 0
for idx, row in test_df.iterrows():
    text = f"{row.get('Product Description', '')} {row.get('Specifications', '')}"
    matches = []
    for pat in storage_patterns:
        m = pat.findall(text)
        if m:
            matches.extend(m)
    if matches:
        found += 1

print(f"Products with explicit storage text: {found} (Previously only 129 were filled!)")
