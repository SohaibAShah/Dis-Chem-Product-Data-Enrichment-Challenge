import pandas as pd
import json

df = pd.read_csv('submissions/submission_v2_text_enhanced_crlf_bom.csv')
weights = [json.loads(w) for w in df['weight'] if json.loads(w).get('value')]
print(f"Total existing non-empty weights: {len(weights)}")
print("Sample 15 existing weights:")
for w in weights[:15]:
    print(" ", w)
