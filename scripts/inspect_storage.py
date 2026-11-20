import pandas as pd
import json

df = pd.read_csv('submissions/submission_v2_text_enhanced_crlf_bom.csv')
storage = [json.loads(s) for s in df['storage_instructions'] if json.loads(s)]
print(f"Total existing non-empty storage: {len(storage)}")
print("Sample 15 existing storage:")
for s in storage[:15]:
    print(" ", s)
