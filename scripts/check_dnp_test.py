import pandas as pd
import json

test_df = pd.read_csv("Test_Masked.csv")
print("Total test records:", len(test_df))

dnp_counts = {}
for idx, row in test_df.iterrows():
    dnp = row.get("do_not_predict_fields")
    if pd.notna(dnp) and dnp:
        try:
            fields = json.loads(dnp) if isinstance(dnp, str) else dnp
            for f in fields:
                dnp_counts[f] = dnp_counts.get(f, 0) + 1
        except:
            pass

print("Fields in do_not_predict_fields across Test_Masked:")
for k, v in sorted(dnp_counts.items(), key=lambda x: -x[1]):
    print(f"  {k}: {v}")
