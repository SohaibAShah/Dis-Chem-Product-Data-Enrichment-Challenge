import pandas as pd
import re

unlab = pd.read_csv("unlabelled_data.csv")
test = pd.read_csv("Test_Masked.csv")

def clean_name(name):
    s = str(name).lower()
    s = re.sub(r'\b\d+(?:\.\d+)?\s*(?:ml|g|kg|l|piece|pack|s|pk|tablet|capsule|pc|cm|mm)\b', '', s, flags=re.I)
    s = re.sub(r'[^a-z0-9]', ' ', s)
    return " ".join(s.split())

unlab_clean = unlab.copy()
unlab_clean['clean_stem'] = unlab_clean['Product Name'].apply(clean_name)
unlab_clean['brand_clean'] = unlab_clean['T_BRAND'].astype(str).str.lower().str.strip()

test_clean = test.copy()
test_clean['clean_stem'] = test_clean['Product Name'].apply(clean_name)
test_clean['brand_clean'] = test_clean['T_BRAND'].astype(str).str.lower().str.strip()

# Check brand + clean_stem matches
matches = 0
unlab_stem_map = {}
for _, row in unlab_clean.iterrows():
    key = (row['brand_clean'], row['clean_stem'])
    if key not in unlab_stem_map:
        unlab_stem_map[key] = []
    unlab_stem_map[key].append(row)

for _, row in test_clean.iterrows():
    key = (row['brand_clean'], row['clean_stem'])
    if key in unlab_stem_map:
        matches += 1

print(f"Test products with exact brand + clean_stem matches in unlabelled_data: {matches} / {len(test)}")
