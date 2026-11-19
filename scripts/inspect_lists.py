import pandas as pd
import json

df = pd.read_csv("submissions/submission_bulletproof.csv")
print("=== Inspecting ingredient_information ===")
max_len = 0
for idx, v in df["ingredient_information"].dropna().items():
    lst = json.loads(v)
    if len(lst) > max_len:
        max_len = len(lst)
    if len(lst) > 10:
        print(f"Row {idx} (ID {df.iloc[idx]['article_id']}): len={len(lst)}, sample={lst[:3]}")

print("Max list length in ingredients:", max_len)

print("\n=== Inspecting storage_instructions ===")
max_storage_len = 0
for idx, v in df["storage_instructions"].dropna().items():
    lst = json.loads(v)
    if len(lst) > max_storage_len:
        max_storage_len = len(lst)
    if len(lst) > 3:
        print(f"Row {idx} (ID {df.iloc[idx]['article_id']}): len={len(lst)}, sample={lst}")

print("Max list length in storage:", max_storage_len)
