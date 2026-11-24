import pandas as pd
import json

template = pd.read_csv("template.csv")
for i in range(len(template)):
    row = template.iloc[i]
    print(f"\nRow {i}: {row['article_id']} | Name: {row['online_name'][:50]}")
    for c in ['ingredient_information', 'storage_instructions', 'variant_attributes', 'product_specifications', 'weight', 'dimensions', 'nutritional_information']:
        v = str(row[c])
        if v != 'nan':
            print(f"   {c}: {v[:80]}")
