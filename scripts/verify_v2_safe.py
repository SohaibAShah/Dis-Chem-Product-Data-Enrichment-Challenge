import pandas as pd

sample = pd.read_csv("SampleSubmission.csv")
v2 = pd.read_csv("submissions/submission_v2_text_enhanced_crlf_bom.csv")
good = pd.read_csv("submissions/submission_rank_jumper_crlf_bom.csv")

print("Checking header equality:", sample.columns.tolist() == v2.columns.tolist())
print("Checking ID equality:    ", sample["article_id"].tolist() == v2["article_id"].tolist())

# Check byte level
with open("submissions/submission_v2_text_enhanced_crlf_bom.csv", "rb") as f:
    data = f.read()

print("Starts with UTF-8 BOM:   ", data.startswith(b"\xef\xbb\xbf"))
print("CRLF line count:         ", data.count(b"\r\n"))
print("Bare LF count:           ", data.count(b"\n") - data.count(b"\r\n"))

# Diff check vs 0.5347 baseline
structured_cols = [
    'ingredient_information', 'storage_instructions', 'variant_attributes',
    'product_specifications', 'weight', 'dimensions', 'nutritional_information'
]

print("\nDifferences in structured columns vs 0.5347 baseline:")
for c in structured_cols:
    diff = (v2[c] != good[c]).sum()
    print(f"  {c}: {diff} diffs")

print("\nDifferences in text columns vs 0.5347 baseline:")
for c in ['online_name', 'short_description', 'long_description']:
    diff = (v2[c] != good[c]).sum()
    print(f"  {c}: {diff} diffs")
