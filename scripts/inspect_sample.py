import pandas as pd
import json

df = pd.read_csv("SampleSubmission.csv")
print("Sample columns:", list(df.columns))
print("Sample shape:", df.shape)
print("Sample row 0:")
for k, v in df.iloc[0].items():
    print(f"  {k}: {repr(v)}")
