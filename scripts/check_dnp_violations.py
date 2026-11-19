import pandas as pd
import json

test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")
sub_df = pd.read_csv("submissions/submission_bulletproof.csv").set_index("article_id")

violation_count = 0
for art_id, row in sub_df.iterrows():
    if art_id in test_df.index:
        dnp = test_df.loc[art_id, "do_not_predict_fields"]
        if pd.notna(dnp) and dnp:
            try:
                fields = json.loads(dnp) if isinstance(dnp, str) else dnp
                for f in fields:
                    if f in row.index:
                        val = row[f]
                        if pd.notna(val) and str(val).strip() != "":
                            print(f"Violation: record {art_id}, field {f} has value: {val}")
                            violation_count += 1
            except:
                pass

print(f"Total violations of do_not_predict_fields in submission_bulletproof: {violation_count}")
