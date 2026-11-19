import pandas as pd

df = pd.read_csv("submissions/baseline_submission.csv")
print("Shape:", df.shape)
print("Columns:", list(df.columns))
print("First row ID:", df.iloc[0]["article_id"])
print("Last row ID:", df.iloc[-1]["article_id"])
