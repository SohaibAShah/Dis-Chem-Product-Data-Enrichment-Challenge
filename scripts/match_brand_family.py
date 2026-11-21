import pandas as pd
import re

test_df = pd.read_csv("Test_Masked.csv")
unlabelled_df = pd.read_csv("unlabelled_data.csv")

# Clean product title to remove size, flavor, variant
def get_clean_stem(name):
    s = str(name).lower()
    # remove common volumes and weights
    s = re.sub(r'\b\d+(?:\.\d+)?\s*(?:ml|g|kg|l|piece|pack|s|pk|tablet|capsule|pc|cm|mm)\b', '', s, flags=re.I)
    # remove trailing digits or punctuation
    s = re.sub(r'[\(\)\[\],\-\/]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

test_df["stem"] = test_df["Product Name"].apply(get_clean_stem)
unlabelled_df["stem"] = unlabelled_df["Product Name"].apply(get_clean_stem)

print("Checking title stem matches...")
test_stems = set(test_df["stem"])
unlabelled_stems = set(unlabelled_df["stem"])
overlap = test_stems.intersection(unlabelled_stems)
print(f"Total overlapping title stems: {len(overlap)}")

# Sample matches
count = 0
for st in list(overlap)[:10]:
    t_match = test_df[test_df["stem"] == st]
    u_match = unlabelled_df[unlabelled_df["stem"] == st]
    print(f"\nStem: '{st}'")
    print(f"  Test: {t_match.iloc[0]['Product Name']} (ID: {t_match.iloc[0]['record_id']})")
    print(f"  Unlabelled: {u_match.iloc[0]['Product Name']} (ID: {u_match.iloc[0]['record_id']})")
    specs = str(u_match.iloc[0]["Specifications"])
    if pd.notna(specs) and "<table>" in specs:
        print("  Unlabelled specs found!")
