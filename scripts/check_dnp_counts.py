import pandas as pd
import json
from collections import Counter

df = pd.read_csv("Test_Masked.csv")
dnp_counts = Counter()
for val in df['do_not_predict_fields']:
    if pd.notna(val) and val.strip():
        try:
            fields = json.loads(val)
            for f in fields:
                dnp_counts[f] += 1
        except:
            pass

print("Do Not Predict counts across 1,157 test rows:")
for k, v in dnp_counts.most_common():
    print(f"  {k}: {v} rows (Allowed: {1157 - v})")
