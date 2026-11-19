import json
import pandas as pd

df = pd.read_csv("submissions/submission_bulletproof.csv")
print("Total rows:", len(df))

# Check each structured field
for col in ['ingredient_information', 'storage_instructions', 'variant_attributes', 'product_specifications', 'weight', 'dimensions', 'nutritional_information']:
    non_nulls = df[col].dropna()
    print(f"\n--- Column: {col} (non-null: {len(non_nulls)}) ---")
    types_found = set()
    sample_val = None
    for idx, v in non_nulls.items():
        try:
            parsed = json.loads(v)
            types_found.add(type(parsed).__name__)
            if sample_val is None:
                sample_val = parsed
        except Exception as e:
            types_found.add(f"JSON_ERROR: {e}")
    print("Types in JSON:", types_found)
    print("Sample:", repr(sample_val)[:120])
