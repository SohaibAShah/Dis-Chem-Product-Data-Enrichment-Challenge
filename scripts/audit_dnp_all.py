import pandas as pd
import json

test_df = pd.read_csv('Test_Masked.csv')
print("Total test records:", len(test_df))

dnp_counts = {}
for idx, val in test_df['do_not_predict_fields'].items():
    if pd.notna(val) and val:
        try:
            fields = json.loads(val) if isinstance(val, str) else val
            for f in fields:
                dnp_counts[f] = dnp_counts.get(f, 0) + 1
        except:
            pass

print("\nDo Not Predict Fields frequencies across 1157 rows:")
for f, count in sorted(dnp_counts.items(), key=lambda x: x[1], reverse=True):
    print(f"  {f}: {count} rows ({count/len(test_df)*100:.1f}%)")
