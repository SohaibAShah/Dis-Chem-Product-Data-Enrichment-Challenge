import pandas as pd

df = pd.read_csv("unlabelled_data.csv", usecols=['record_id', 'Product Name', 'T_BRAND', 'category_group'])
print(f"Total rows in unlabelled_data.csv: {len(df)}")
test_df = pd.read_csv("Test_Masked.csv", usecols=['record_id', 'Product Name', 'T_BRAND', 'category_group'])
print(f"Total rows in Test_Masked.csv: {len(test_df)}")

# Check overlap of record_id
overlap = set(test_df['record_id']).intersection(set(df['record_id']))
print(f"Overlap between test and unlabelled record_ids: {len(overlap)}")

# Check overlap of brands
test_brands = set(test_df['T_BRAND'].dropna())
unlab_brands = set(df['T_BRAND'].dropna())
print(f"Test brands: {len(test_brands)}, Unlabelled brands: {len(unlab_brands)}, Common brands: {len(test_brands.intersection(unlab_brands))}")
