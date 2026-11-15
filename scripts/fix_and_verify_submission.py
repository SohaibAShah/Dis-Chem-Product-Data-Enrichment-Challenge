import json
import pandas as pd
from src.validator import (
    REQUIRED_COLUMNS,
    clean_text,
    normalize_variant_attributes,
    normalize_product_specifications,
    normalize_dimensions,
    normalize_weight,
    normalize_nutrition,
    normalize_string_list,
    validate_submission_df
)

def fix_and_normalize_submission():
    sample_path = "SampleSubmission.csv"
    test_path = "Test_Masked.csv"
    input_sub_path = "submissions/baseline_submission.csv"
    output_sub_path = "submissions/submission_clean.csv"
    
    sample_df = pd.read_csv(sample_path)
    test_df = pd.read_csv(test_path)
    sub_df = pd.read_csv(input_sub_path)
    
    print(f"Loaded input submission with {len(sub_df)} rows.")

    # 1. Clean plain text columns
    text_cols = ["online_name", "short_description", "long_description"]
    for col in text_cols:
        sub_df[col] = sub_df[col].apply(lambda v: clean_text(v) if pd.notna(v) and clean_text(v) else None)

    # 2. Normalize and sanitize all structured JSON columns
    sub_df["ingredient_information"] = sub_df["ingredient_information"].apply(normalize_string_list)
    sub_df["storage_instructions"] = sub_df["storage_instructions"].apply(normalize_string_list)
    sub_df["variant_attributes"] = sub_df["variant_attributes"].apply(normalize_variant_attributes)
    sub_df["product_specifications"] = sub_df["product_specifications"].apply(normalize_product_specifications)
    sub_df["weight"] = sub_df["weight"].apply(normalize_weight)
    sub_df["dimensions"] = sub_df["dimensions"].apply(normalize_dimensions)
    sub_df["nutritional_information"] = sub_df["nutritional_information"].apply(normalize_nutrition)

    # 3. Strict Reindexing to match SampleSubmission.csv order
    sub_df["article_id"] = sub_df["article_id"].astype(int)
    sample_ids = sample_df["article_id"].astype(int).tolist()
    sub_df = sub_df.set_index("article_id").reindex(sample_ids).reset_index()
    sub_df = sub_df[REQUIRED_COLUMNS]

    # 4. Strict enforcement of do_not_predict_fields
    test_lookup = test_df.set_index("record_id")
    for idx, row in sub_df.iterrows():
        art_id = row["article_id"]
        if art_id in test_lookup.index:
            t_row = test_lookup.loc[art_id]
            dnp_raw = t_row["do_not_predict_fields"]
            if pd.notna(dnp_raw) and dnp_raw:
                try:
                    dnp_list = json.loads(dnp_raw) if isinstance(dnp_raw, str) else dnp_raw
                    for f in dnp_list:
                        if f in sub_df.columns:
                            sub_df.at[idx, f] = None
                except Exception:
                    pass

    # 5. Save clean submission (UTF-8, LF)
    sub_df.to_csv(output_sub_path, index=False, lineterminator="\n")
    print(f"Saved cleaned submission to {output_sub_path}")
    
    # Also save BOM version (matching SampleSubmission.csv raw format)
    bom_path = "submissions/submission_clean_bom.csv"
    sub_df.to_csv(bom_path, index=False, encoding="utf-8-sig", lineterminator="\n")
    print(f"Saved BOM version to {bom_path}")

    # 6. Comprehensive Verification
    with open(output_sub_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
        print(f"Physical line count: {len(lines)} (Expected: 1158)")
        assert len(lines) == 1158, f"Line count {len(lines)} != 1158!"
        
    reloaded = pd.read_csv(output_sub_path)
    assert reloaded["article_id"].tolist() == sample_df["article_id"].tolist(), "IDs do not match SampleSubmission exactly!"
    print("✓ Article IDs match SampleSubmission.csv 100% in exact order!")
    
    is_valid, errs = validate_submission_df(reloaded, expected_ids=sample_ids)
    print(f"Schema Validation Result: {'PASSED (0 errors, 0 nulls inside JSON)' if is_valid else 'FAILED'}")
    if not is_valid:
        for e in errs[:10]:
            print("  -", e)

if __name__ == "__main__":
    fix_and_normalize_submission()
