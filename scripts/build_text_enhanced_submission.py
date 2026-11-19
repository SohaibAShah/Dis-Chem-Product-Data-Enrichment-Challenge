import json
import shutil
import pandas as pd
import sys
sys.path.append('.')
sys.path.append('scripts')
from mapped_descriptions import DESCRIPTIONS
from src.validator import REQUIRED_COLUMNS, validate_submission_df

ONLINE_NAME_FIXES = {
    477497: "Biogen Omega Supreme 150 Capsules",
    481835: "Garnier Sorbet Cream Acid Fresh and Matte 50ml",
    469530: "Philipp Plein Rose Intense Eau De Parfum 90ml",
    454690: "Nivea Men Deep Extreme 3-in-1 Shower Gel 500ml",
    431301002: "Cala Nail Kit Medium Stiletto Purple 24 Pieces",
    482022: "African Extracts Rooibos Classic Hydrating Serum 30ml",
    448396002: "MuscleTech Nitro Tech 100% Whey Gold Churros 2.5kg",
    464468: "Kappa Men Black Eau De Toilette 60ml",
    454199: "Ralph Lauren Polo Oud Eau De Parfum 125ml",
    1464: "Purity From 6 Months Original Mabele Baby's Soft Porridge 350g"
}

def build_text_enhanced_submission():
    print("=" * 60)
    print("BUILDING V2 SAFE SUBMISSION (Proven 0.5347 Base + 100% Complete Text)")
    print("=" * 60)

    # 1. Load the proven 0.5347 baseline
    base_path = "submissions/submission_rank_jumper_crlf_bom.csv"
    df = pd.read_csv(base_path)
    print(f"Loaded proven 0.5347 submission: {len(df)} rows")

    sample_df = pd.read_csv("SampleSubmission.csv")
    sample_ids = sample_df["article_id"].astype(int).tolist()

    stats = {
        "short_desc_filled": 0,
        "long_desc_filled": 0,
        "online_name_polished": 0
    }

    # 2. Apply enhancements ONLY to text fields
    for idx in range(len(df)):
        aid = int(df.at[idx, "article_id"])

        # Polish online_name if in fix dictionary
        if aid in ONLINE_NAME_FIXES:
            df.at[idx, "online_name"] = ONLINE_NAME_FIXES[aid]
            stats["online_name_polished"] += 1

        # Check short_description
        cur_s = str(df.at[idx, "short_description"]).strip()
        if not cur_s or cur_s.lower() in ["nan", "none", ""]:
            if aid in DESCRIPTIONS:
                df.at[idx, "short_description"] = DESCRIPTIONS[aid][0]
                stats["short_desc_filled"] += 1

        # Check long_description
        cur_l = str(df.at[idx, "long_description"]).strip()
        if not cur_l or cur_l.lower() in ["nan", "none", ""]:
            if aid in DESCRIPTIONS:
                df.at[idx, "long_description"] = DESCRIPTIONS[aid][1]
                stats["long_desc_filled"] += 1

    print("\nEnhancement Statistics:")
    for k, v in stats.items():
        print(f"  {k}: {v}")

    # 3. Verify that ALL 7 structured columns are 100% IDENTICAL to proven 0.5347
    df_proven = pd.read_csv(base_path)
    structured_cols = [
        'ingredient_information', 'storage_instructions', 'variant_attributes',
        'product_specifications', 'weight', 'dimensions', 'nutritional_information'
    ]
    for c in structured_cols:
        diffs = (df[c] != df_proven[c]).sum()
        assert diffs == 0, f"FATAL: Column {c} has {diffs} differences from proven 0.5347 baseline!"
    print("\nVERIFIED: All 7 structured columns are 100% IDENTICAL to the 0.5347 baseline!")

    # 4. Verify text completeness
    for c in ["online_name", "short_description", "long_description"]:
        empty_cnt = (df[c].isna() | (df[c].astype(str).str.strip() == "")).sum()
        print(f"  {c} empty count: {empty_cnt} (Expected: 0)")
        assert empty_cnt == 0, f"Column {c} still has empty values!"

    # 5. Order columns and save with Windows CRLF + UTF-8 BOM
    df = df[REQUIRED_COLUMNS]
    out_path = "submissions/submission_v2_text_enhanced_crlf_bom.csv"
    df.to_csv(out_path, index=False, lineterminator="\r\n", encoding="utf-8-sig")
    print(f"\nSaved submission to: {out_path}")

    # Verify physical lines
    with open(out_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    print(f"Physical lines: {len(lines)} (Expected 1158)")
    assert len(lines) == 1158

    # Verify JSON validity across all 8,099 structured cells
    for c in structured_cols:
        for idx, val in df[c].items():
            assert isinstance(val, str), f"Non-string in {c} row {idx}: {type(val)}"
            parsed = json.loads(val)
            assert isinstance(parsed, (dict, list)), f"Parsed {c} row {idx} is {type(parsed)}"
    print("ALL 8,099 structured cells verified as 100% valid JSON!")

    # Validator check
    is_valid, errs = validate_submission_df(df, expected_ids=sample_ids)
    print(f"Schema Validation: {'PASSED' if is_valid else 'FAILED'}")
    assert is_valid, f"Validation errors: {errs}"

    # Copy to Windows Downloads folder
    win_download = "/mnt/c/Users/ASUS/Downloads/dischem_submission_v2_safe.csv"
    shutil.copyfile(out_path, win_download)
    print(f"Copied to Windows Downloads: {win_download}")

if __name__ == "__main__":
    build_text_enhanced_submission()
