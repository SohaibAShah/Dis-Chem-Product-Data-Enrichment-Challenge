import pandas as pd
import json

df = pd.read_csv("template.csv")
for i in range(len(df)):
    row = df.iloc[i]
    print(f"\n=== Row {i}: ID {row['article_id']} ===")
    for col in ['ingredient_information', 'storage_instructions', 'variant_attributes', 'product_specifications', 'weight', 'dimensions', 'nutritional_information']:
        v = row[col]
        if pd.notna(v):
            print(f"  {col}: {repr(v)[:100]}")
        else:
            print(f"  {col}: <BLANK>")
