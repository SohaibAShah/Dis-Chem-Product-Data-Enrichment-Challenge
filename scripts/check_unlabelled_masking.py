import pandas as pd

df = pd.read_csv("unlabelled_data.csv", nrows=10)
print("Unlabelled data row 0:")
for c in df.columns:
    val = str(df.iloc[0][c])
    print(f"  {c}: {val[:100]}")

print("\nChecking if unlabelled has [MASKED]:")
masked_count = 0
for idx, r in df.iterrows():
    specs = str(r.get("Specifications", ""))
    if "[MASKED]" in specs:
        masked_count += 1
print(f"Masked specs count in first 10 rows: {masked_count}/10")
