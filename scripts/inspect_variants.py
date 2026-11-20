import pandas as pd
import json

df = pd.read_csv('submissions/submission_v2_text_enhanced_crlf_bom.csv')
variants = [json.loads(v) for v in df['variant_attributes'] if any(json.loads(v).values())]
print(f"Total existing non-empty variants: {len(variants)}")
print("Sample 15 existing variants:")
for v in variants[:15]:
    print(" ", v)
