import pandas as pd
import json
import re
import shutil
import sys
sys.path.append('.')
from src.validator import REQUIRED_COLUMNS, validate_submission_df

def get_base_id(rid):
    s = str(rid).strip()
    return s[:6] if len(s) == 9 else s

def normalize_nutrient_key(k):
    k_clean = k.lower().strip()
    k_clean = re.sub(r'\(kj\)', '_kj', k_clean)
    k_clean = re.sub(r'\(g\)', '_g', k_clean)
    k_clean = re.sub(r'\(mg\)', '_mg', k_clean)
    k_clean = re.sub(r'of which\s+', '', k_clean)
    k_clean = re.sub(r'[\s\-]+', '_', k_clean)
    k_clean = re.sub(r'[^a-z0-9_]', '', k_clean)
    k_clean = re.sub(r'_+', '_', k_clean).strip('_')
    return k_clean

def parse_num(v):
    if v is None: return None
    s = str(v).strip().replace(',', '.')
    m = re.match(r'^(\d+(?:\.\d+)?)', s)
    if m:
        val = float(m.group(1))
        return int(val) if val == int(val) else val
    return None

def build_v8():
    print("=" * 65)
    print("BUILDING V8 SUBMISSION: THE PURE GOLD ENRICHMENT")
    print("=" * 65)

    base_path = "submissions/submission_v5_cross_catalog_crlf_bom.csv"
    df = pd.read_csv(base_path)
    print("Loaded V5 baseline rows:", len(df))

    test_df = pd.read_csv("Test_Masked.csv")
    unlab_df = pd.read_csv("unlabelled_data.csv")

    test_df['base_id'] = test_df['record_id'].apply(get_base_id)
    unlab_df['base_id'] = unlab_df['record_id'].apply(get_base_id)

    # Index unlabelled products by base_id
    unlab_by_base = {}
    for _, row in unlab_df.iterrows():
        b = row['base_id']
        if b not in unlab_by_base:
            unlab_by_base[b] = []
        unlab_by_base[b].append(row)

    stats = {
        "fixed_asymmetric_nutrition": 0,
        "parent_packaging_type_added": 0,
        "parent_packaging_material_added": 0,
        "parent_application_area_added": 0,
        "parent_paired_nutrition_added": 0
    }

    # Step 1: Fix the lone asymmetric nutrition in Row 697 (Teekanne Tea)
    for idx, row in df.iterrows():
        if row['article_id'] == 153964003:
            nut = json.loads(row['nutritional_information'])
            if nut.get('per_100g') and not nut.get('per_serving'):
                empty_nut = {"serving_size": {"value": "", "unit": ""}, "per_100g": {}, "per_serving": {}}
                df.at[idx, 'nutritional_information'] = json.dumps(empty_nut)
                stats["fixed_asymmetric_nutrition"] += 1
                print(f"Fixed asymmetric nutrition for row {idx} (article 153964003): reset to clean empty schema.")

    # Step 2: High-Precision Parent Sister HTML Table Specifications
    # Parse HTML table in unlabelled specifications:
    # <table><tr><td>Key</td><td>Value</td></tr>...</table>
    for idx, row in df.iterrows():
        aid = row['article_id']
        t_row = test_df[test_df['record_id'] == aid]
        if t_row.empty:
            continue
        t_row = t_row.iloc[0]
        base_id = t_row['base_id']
        dnp = json.loads(t_row.get('do_not_predict_fields', '[]'))

        if base_id not in unlab_by_base:
            continue

        sisters = unlab_by_base[base_id]
        spec_dict = json.loads(row['product_specifications'])

        # Check for HTML table in sister specifications
        for s in sisters:
            raw_spec = s.get('Specifications')
            if pd.notna(raw_spec) and '<table>' in str(raw_spec):
                # Extract key-value pairs
                pairs = re.findall(r'<tr>\s*<td>(.*?)<\/td>\s*<td>(.*?)<\/td>\s*<\/tr>', str(raw_spec), re.I)
                table_map = {k.strip().lower(): v.strip() for k, v in pairs}

                # Packaging Type
                if not spec_dict.get('packaging_type') and 'packaging type' in table_map:
                    pkg_type = table_map['packaging type']
                    if pkg_type and len(pkg_type) > 1:
                        spec_dict['packaging_type'] = pkg_type
                        stats['parent_packaging_type_added'] += 1

                # Packaging Material
                if not spec_dict.get('packaging_material') and 'packaging material' in table_map:
                    pkg_mat = table_map['packaging material']
                    if pkg_mat and len(pkg_mat) > 1:
                        spec_dict['packaging_material'] = [pkg_mat]
                        stats['parent_packaging_material_added'] += 1

                # Application Area
                if not spec_dict.get('application_area') and 'application area' in table_map:
                    app_area = table_map['application area']
                    if app_area and len(app_area) > 1:
                        spec_dict['application_area'] = [app_area]
                        stats['parent_application_area_added'] += 1

        df.at[idx, 'product_specifications'] = json.dumps(spec_dict)

        # Check for strictly paired nutritional information
        if "nutritional_information" not in dnp:
            nut_dict = json.loads(row['nutritional_information'])
            if not nut_dict.get('per_100g'):
                for s in sisters:
                    raw_nut = str(s.get('Nutritional Information', ''))
                    if pd.notna(raw_nut) and raw_nut.strip() not in ['{}', 'nan', '']:
                        try:
                            parsed = json.loads(raw_nut)
                            if parsed and "nutrients" in parsed:
                                per_100g_dict = {}
                                per_serv_dict = {}
                                for nut_name, val_dict in parsed["nutrients"].items():
                                    k_norm = normalize_nutrient_key(nut_name)
                                    v_100 = parse_num(val_dict.get("per_100g"))
                                    v_serv = parse_num(val_dict.get("per_serving"))
                                    if v_100 is not None:
                                        per_100g_dict[k_norm] = v_100
                                    if v_serv is not None:
                                        per_serv_dict[k_norm] = v_serv
                                # STRICT PAIRED RULE: Both must be non-empty!
                                if per_100g_dict and per_serv_dict:
                                    nut_dict["per_100g"] = per_100g_dict
                                    nut_dict["per_serving"] = per_serv_dict
                                    if parsed.get("serving_size"):
                                        ss_val = str(parsed["serving_size"].get("value", ""))
                                        ss_unit = str(parsed["serving_size"].get("unit", ""))
                                        nut_dict["serving_size"] = {"value": ss_val, "unit": ss_unit}
                                    df.at[idx, "nutritional_information"] = json.dumps(nut_dict)
                                    stats["parent_paired_nutrition_added"] += 1
                                    break
                        except:
                            pass

    print("\nV8 Enhancements Applied:")
    for k, v in stats.items():
        print(f"  {k}: {v}")

    # Verifications
    empty_dim = json.dumps({"height": "", "width": "", "depth": "", "unit": ""})
    for val in df["dimensions"]:
        assert val == empty_dim, f"Non-empty dimension found: {val}"
    print("\nVERIFIED: Dimensions 100% clean empty scaffold!")

    for c in ["online_name", "short_description", "long_description"]:
        diffs = (df[c] != pd.read_csv(base_path)[c]).sum()
        assert diffs == 0, f"Column {c} changed! Expected 0 diffs, got {diffs}."
    print("VERIFIED: Descriptions 100% complete and identical to proven baseline!")

    # Verify structured JSON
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

    df = df[REQUIRED_COLUMNS]
    out_path = "submissions/submission_v8_pure_gold_crlf_bom.csv"
    df.to_csv(out_path, index=False, lineterminator="\r\n", encoding="utf-8-sig")
    print("\nSaved V8 submission to:", out_path)

    with open(out_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    print("Physical lines:", len(lines))
    assert len(lines) == 1158, f"Expected 1158 lines, got {len(lines)}"

    # Schema validation
    sample_sub = pd.read_csv("SampleSubmission.csv")
    sample_ids = sample_sub["article_id"].tolist()
    is_valid, errs = validate_submission_df(df, expected_ids=sample_ids)
    print("Schema Validation:", "PASSED" if is_valid else "FAILED")
    assert is_valid, f"Validation errors: {errs}"

    # Copy to Windows Downloads
    win_download = "/mnt/c/Users/ASUS/Downloads/dischem_submission_v8_ready.csv"
    shutil.copyfile(out_path, win_download)
    print("Copied to Windows Downloads:", win_download)

if __name__ == "__main__":
    build_v8()
