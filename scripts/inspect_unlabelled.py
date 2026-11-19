import pandas as pd

df = pd.read_csv("unlabelled_data.csv", nrows=5)
print("Unlabelled columns:")
print(list(df.columns))

# Let's see how many brands match Test_Masked
test_df = pd.read_csv("Test_Masked.csv")
test_brands = set(test_df["T_BRAND"].dropna())
unlabelled_df = pd.read_csv("unlabelled_data.csv", usecols=["T_BRAND", "T_CATEGORY", "Product Name"])
unlabelled_brands = set(unlabelled_df["T_BRAND"].dropna())
overlap = test_brands.intersection(unlabelled_brands)
print(f"\nTest brands: {len(test_brands)}, Unlabelled brands: {len(unlabelled_brands)}, Overlap: {len(overlap)}")
