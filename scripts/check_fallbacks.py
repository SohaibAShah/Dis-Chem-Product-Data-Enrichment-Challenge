import pandas as pd
import json

df = pd.read_csv("submissions/baseline_submission.csv")
test_df = pd.read_csv("Test_Masked.csv")

# A row was a fallback if it failed all LLM attempts and has no product_specifications even though it wasn't in DNP
fallback_ids = []
for i in range(len(df)):
    row = df.iloc[i]
    test_row = test_df.iloc[i]
    dnp = json.loads(test_row["do_not_predict_fields"]) if pd.notna(test_row["do_not_predict_fields"]) else []
    
    # If product_specifications is not in DNP but is null in submission, likely a fallback
    if "product_specifications" not in dnp and pd.isna(row["product_specifications"]):
        fallback_ids.append(row["article_id"])

print(f"Total rows requiring refinement/re-enrichment: {len(fallback_ids)} / {len(df)}")
if fallback_ids:
    print("Sample fallback IDs:", fallback_ids[:10])
