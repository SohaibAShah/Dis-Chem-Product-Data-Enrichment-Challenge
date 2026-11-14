import pandas as pd

df = pd.read_csv("unlabelled_data.csv")
print(f"Total unlabelled rows: {len(df)}")
print("Non-null counts:")
for col in df.columns:
    print(f"  {col}: {df[col].notna().sum()} ({df[col].notna().mean()*100:.1f}%)")

print("\nSample brands:")
print(df["T_BRAND"].value_counts().head(10))

print("\nSample categories:")
print(df["category_group"].value_counts().head(10))
