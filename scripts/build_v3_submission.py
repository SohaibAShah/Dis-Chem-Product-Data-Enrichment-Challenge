import json
import re
import shutil
import sys
sys.path.append('.')
import pandas as pd
from src.validator import REQUIRED_COLUMNS, validate_submission_df

def clean_sentence(s):
    s = str(s).strip()
    s = re.sub(r'^[•\-\*\s]+', '', s)
    s = re.sub(r'^storage:\s*', '', s, flags=re.I)
    s = s.strip()
    if s and not s.endswith('.'):
        s += '.'
    return s.capitalize()

def build_v3_enhanced():
    print("=" * 60)
    print("BUILDING V3 ENHANCED SUBMISSION (Based on 0.5377 Proven Baseline)")
    print("=" * 60)

    # 1. Load the proven 0.5377 baseline
    base_path = "submissions/submission_v2_text_enhanced_crlf_bom.csv"
    df = pd.read_csv(base_path)
    print(f"Loaded baseline: {len(df)} rows")

    test_df = pd.read_csv("Test_Masked.csv")
    test_df['record_id'] = test_df['record_id'].astype(int)
    test_df = test_df.set_index('record_id')

    sample_df = pd.read_csv("SampleSubmission.csv")
    sample_ids = sample_df["article_id"].astype(int).tolist()

    stats = {
        "weights_added": 0,
        "variants_added": 0,
        "storage_added": 0
    }

    # Banned products for weight (e.g. baby bouncers with weight limits)
    weight_blacklist = {309962, 463599001, 106268, 143205}

    # 2. Iterate and apply high-precision additions
    for idx in range(len(df)):
        aid = int(df.at[idx, "article_id"])
        t_row = test_df.loc[aid]
        p_name = str(t_row.get("Product Name", ""))
        dnp = str(t_row.get("do_not_predict_fields", ""))

        # --- A. WEIGHT ADDITIONS ---
        cur_wt = json.loads(df.at[idx, "weight"])
        if not cur_wt.get("value") and aid not in weight_blacklist:
            # Exclude multipack expressions
            if " x " not in p_name and " X " not in p_name:
                # Handle comma decimals e.g. 7,7g or 4,5g
                clean_pname = p_name.replace(",", ".")
                m = re.search(r'\b(\d+(?:\.\d+)?)\s*(kg|g)\b', clean_pname, re.I)
                if m:
                    val_str, unit_str = m.group(1), m.group(2).lower()
                    try:
                        fval = float(val_str)
                        valid_val = None
                        if unit_str == "kg" and 0.05 <= fval <= 15.0:
                            valid_val = str(round(fval, 3) if fval != int(fval) else int(fval))
                            valid_unit = "kg"
                        elif unit_str == "g" and 5.0 <= fval <= 5000.0:
                            valid_val = str(round(fval, 1) if fval != int(fval) else int(fval))
                            valid_unit = "g"

                        if valid_val:
                            df.at[idx, "weight"] = json.dumps({"value": valid_val, "unit": valid_unit})
                            stats["weights_added"] += 1
                    except:
                        pass

        # --- B. VARIANT ATTRIBUTES ADDITIONS ---
        cur_var = json.loads(df.at[idx, "variant_attributes"])
        is_empty_var = not any(cur_var.get(k) for k in ["shade", "flavour", "fragrance", "other"])
        if is_empty_var and "variant_attributes" not in dnp:
            cat = str(t_row.get("T_CATEGORY", "")).lower()
            dept = str(t_row.get("T_DEPARTMENT", "")).lower()

            # Flavour additions for ingestible categories (foods, supplements, teas, baby nutrition)
            if any(k in cat or k in dept for k in ["food", "supplement", "nutrition", "vitamin", "tea", "mineral", "shake", "cereal", "baby feeding", "infant"]):
                m_flav = re.search(r'\b(vanilla|chocolate|strawberry|banana|orange|cherry|berry|mango|apple|peach|citrus|mint|caramel|blueberry|chamomile)\b', p_name, re.I)
                if m_flav:
                    flav_name = m_flav.group(1).title()
                    cur_var["flavour"] = [flav_name]
                    df.at[idx, "variant_attributes"] = json.dumps(cur_var)
                    stats["variants_added"] += 1
            # Fragrance additions for body wash / toiletries
            elif any(k in cat or k in dept for k in ["bath", "fragrance", "deodorant", "shower", "soap", "home fragrance"]):
                m_frag = re.search(r'\b(lavender|rose|jasmine|chamomile|eucalyptus|citrus)\b', p_name, re.I)
                if m_frag:
                    frag_name = m_frag.group(1).title()
                    cur_var["fragrance"] = [frag_name]
                    df.at[idx, "variant_attributes"] = json.dumps(cur_var)
                    stats["variants_added"] += 1

        # --- C. STORAGE INSTRUCTIONS ADDITIONS ---
        cur_storage = json.loads(df.at[idx, "storage_instructions"])
        if not cur_storage:
            desc = f"{t_row.get('Short Description', '')} {t_row.get('Product Description', '')}"
            matches = []
            for sentence in re.split(r'[.\r\n]+', desc):
                s_raw = sentence.strip()
                if re.search(r'\b(store (at|below|in)|keep out of reach|refrigerate after|protect from (light|direct sunlight|moisture))\b', s_raw, re.I):
                    cleaned = clean_sentence(s_raw)
                    if 15 <= len(cleaned) <= 120 and cleaned not in matches:
                        matches.append(cleaned)
            if matches:
                df.at[idx, "storage_instructions"] = json.dumps(matches[:2])
                stats["storage_added"] += 1

    print("\nApplied Enhancements:")
    for k, v in stats.items():
        print(f"  {k}: {v}")

    # 3. Integrity Verification vs Baseline
    df_base = pd.read_csv(base_path)
    # Check that locked columns have 0 changes
    for c in ["online_name", "short_description", "long_description", "product_specifications", "dimensions", "nutritional_information"]:
        diffs = (df[c] != df_base[c]).sum()
        assert diffs == 0, f"FATAL: Column {c} changed! Expected 0 diffs, got {diffs}."
    print("\nVERIFIED: Text, product_specifications, dimensions, and nutrition are 100% locked!")

    # Check dimensions is 100% empty scaffold
    empty_dim = json.dumps({"height": "", "width": "", "depth": "", "unit": ""})
    for val in df["dimensions"]:
        assert val == empty_dim, f"Non-empty dimension found: {val}"
    print("VERIFIED: Dimensions are 100% clean empty scaffold across all 1157 rows!")

    # Check JSON validity across all 8,099 structured cells
    structured_cols = [
        'ingredient_information', 'storage_instructions', 'variant_attributes',
        'product_specifications', 'weight', 'dimensions', 'nutritional_information'
    ]
    for c in structured_cols:
        for idx, val in df[c].items():
            assert isinstance(val, str), f"Non-string in {c} row {idx}: {type(val)}"
            parsed = json.loads(val)
            assert isinstance(parsed, (dict, list)), f"Parsed {c} row {idx} is {type(parsed)}"
    print("VERIFIED: ALL 8,099 structured cells are 100% valid JSON!")

    # Order columns
    df = df[REQUIRED_COLUMNS]

    # Save
    out_path = "submissions/submission_v3_enhanced_crlf_bom.csv"
    df.to_csv(out_path, index=False, lineterminator="\r\n", encoding="utf-8-sig")
    print(f"\nSaved submission to {out_path}")

    # Check physical line count
    with open(out_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    print(f"Physical lines: {len(lines)} (Expected: 1158)")
    assert len(lines) == 1158

    # Schema Validation
    is_valid, errs = validate_submission_df(df, expected_ids=sample_ids)
    print(f"Schema Validation: {'PASSED' if is_valid else 'FAILED'}")
    assert is_valid, f"Validation errors: {errs}"

    # Copy to Windows Downloads folder
    win_download = "/mnt/c/Users/ASUS/Downloads/dischem_submission_v3_enhanced.csv"
    shutil.copyfile(out_path, win_download)
    print(f"Copied to Windows Downloads: {win_download}")

if __name__ == "__main__":
    build_v3_enhanced()
