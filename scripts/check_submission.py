import pandas as pd

df = pd.read_csv("submissions/baseline_submission.csv")
print(f"=== Baseline Submission Stats ===")
print(f"Shape: {df.shape}")
print("Non-null counts:")
for col in df.columns:
    print(f"  {col}: {df[col].notna().sum()} / {len(df)} ({df[col].notna().mean()*100:.1f}%)")

# Check fallback rows (where product_specifications and variant_attributes are both null and not in dnp)
test_df = pd.read_csv("Test_Masked.csv")
print("\nFirst 3 rows sample:")
for i in range(3):
    print(f"\n--- Row {i+1} (ID {df.iloc[i]['article_id']}) ---")
    for col in df.columns:
        if pd.notna(df.iloc[i][col]):
            print(f"  {col}: {str(df.iloc[i][col])[:100]}")
