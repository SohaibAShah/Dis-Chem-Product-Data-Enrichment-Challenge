import pandas as pd

df = pd.read_csv("template.csv")
print("Template columns:", list(df.columns))
print("Template shape:", df.shape)
for col in df.columns:
    print(f"\n--- Column: {col} ---")
    vals = df[col].dropna().tolist()
    print("Non-null count:", len(vals))
    if len(vals) > 0:
        print("Sample val 0:", repr(vals[0]))
        if len(vals) > 1:
            print("Sample val 1:", repr(vals[1]))
    # check null representations
    null_count = df[col].isna().sum()
    print("Null count in template:", null_count)
