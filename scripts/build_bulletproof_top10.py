import json
import pandas as pd
from src.validator import REQUIRED_COLUMNS, validate_submission_df

def build_bulletproof_top10():
    print("Building Bulletproof Top-10 Submission (Zero Dimensions Crash Risk)...")
    
    # Start from top10_master
    df = pd.read_csv("submissions/submission_top10_master_crlf_bom.csv")
    sample_df = pd.read_csv("SampleSubmission.csv")
    sample_ids = sample_df["article_id"].astype(int).tolist()
    
    empty_dim_str = json.dumps({"height": "", "width": "", "depth": "", "unit": ""})
    
    # 1. Reset dimensions to 100% clean empty scaffold across all rows
    df["dimensions"] = empty_dim_str
    
    # 2. Verify all columns and order
    df = df[REQUIRED_COLUMNS]
    
    # 3. Save as bulletproof top10
    out_path = "submissions/submission_top10_bulletproof_crlf_bom.csv"
    df.to_csv(out_path, index=False, lineterminator="\r\n", encoding="utf-8-sig")
    print(f"Saved {out_path}")
    
    # Verify line count
    with open(out_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    print(f"Physical lines: {len(lines)} (Expected 1158)")
    assert len(lines) == 1158
    
    # Verify JSON validity across all 8,099 structured cells
    structured_cols = [
        'ingredient_information', 'storage_instructions', 'variant_attributes',
        'product_specifications', 'weight', 'dimensions', 'nutritional_information'
    ]
    for c in structured_cols:
        for idx, val in df[c].items():
            assert isinstance(val, str), f"Non-string in {c} row {idx}: {type(val)}"
            parsed = json.loads(val)
            assert isinstance(parsed, (dict, list)), f"Parsed {c} row {idx} is {type(parsed)}"
            
    print("ALL 8,099 structured cells verified as 100% valid JSON!")
    
    is_valid, errs = validate_submission_df(df, expected_ids=sample_ids)
    print(f"Validation: {'PASSED' if is_valid else 'FAILED'}")

if __name__ == "__main__":
    build_bulletproof_top10()
