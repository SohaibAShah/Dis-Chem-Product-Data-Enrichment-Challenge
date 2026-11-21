import pandas as pd
import json
import re
import shutil
import sys
sys.path.append('.')
from src.validator import REQUIRED_COLUMNS, validate_submission_df

def get_base_id(rid):
    s = str(rid).strip()
    if len(s) == 9 and s.endswith(('001', '002', '003', '004', '005', '006', '007', '008', '009', '010', '011', '012', '013', '014', '015')):
        return s[:6]
    return s

def get_clean_stem(name):
    s = str(name).lower()
    s = re.sub(r'\b\d+(?:\.\d+)?\s*(?:ml|g|kg|l|piece|pack|s|pk|tablet|capsule|pc|cm|mm)\b', '', s, flags=re.I)
    s = re.sub(r'[\(\)\[\],\-\/]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def normalize_nutrient_key(k):
    # e.g. "Energy (kJ)" -> "energy_kj", "Carbohydrate (g)" -> "carbohydrate_g"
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

def build_v5():
    print("=" * 65)
    print("BUILDING V5 SUBMISSION (Cross-Catalog Sister Product Enrichment)")
    print("=" * 65)

    base_path = "submissions/submission_v4_masterpiece_crlf_bom.csv"
    df = pd.read_csv(base_path)
    print("Loaded V4 baseline rows:", len(df))

    test_df = pd.read_csv("Test_Masked.csv")
    test_df['record_id'] = test_df['record_id'].astype(int)
    test_df = test_df.set_index('record_id')

    unlabelled_df = pd.read_csv("unlabelled_data.csv")
    unlabelled_df["base_id"] = unlabelled_df["record_id"].apply(get_base_id)
    unlabelled_df["stem"] = unlabelled_df["Product Name"].apply(get_clean_stem)

    unlabelled_by_base = {}
    for idx, r in unlabelled_df.iterrows():
        b = r["base_id"]
        unlabelled_by_base.setdefault(b, []).append(r)

    unlabelled_by_stem = {}
    for idx, r in unlabelled_df.iterrows():
        st = r["stem"]
        unlabelled_by_stem.setdefault(st, []).append(r)

    sample_df = pd.read_csv("SampleSubmission.csv")
    sample_ids = sample_df["article_id"].astype(int).tolist()

    stats = {
        "sister_packaging_types_added": 0,
        "sister_packaging_materials_added": 0,
        "sister_recyclable_packaging_added": 0,
        "sister_certifications_added": 0,
        "sister_preparation_states_added": 0,
        "sister_finishes_added": 0,
        "sister_application_areas_added": 0,
        "sister_nutritional_profiles_added": 0
    }

    for idx in range(len(df)):
        aid = int(df.at[idx, "article_id"])
        t_row = test_df.loc[aid]
        b = get_base_id(aid)
        st = get_clean_stem(t_row.get("Product Name", ""))
        dnp = str(t_row.get("do_not_predict_fields", ""))

        cand_rows = []
        if b in unlabelled_by_base:
            cand_rows.extend(unlabelled_by_base[b])
        if st in unlabelled_by_stem:
            for u in unlabelled_by_stem[st]:
                if u["record_id"] not in [c["record_id"] for c in cand_rows]:
                    cand_rows.append(u)

        if not cand_rows:
            continue

        spec_dict = json.loads(df.at[idx, "product_specifications"])
        cur_other = spec_dict.get("other", [])

        # Process sister specifications
        for u in cand_rows:
            specs_str = str(u.get("Specifications", ""))
            if pd.notna(specs_str) and "<table>" in specs_str:
                rows = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", specs_str)
                u_dict = {k.strip().lower(): v.strip() for k, v in rows if v.strip() and v.strip() != "[MASKED]"}

                # 1. Packaging type
                if not spec_dict.get("packaging_type") and "packaging type" in u_dict:
                    pkg_val = u_dict["packaging type"]
                    if pkg_val and pkg_val.lower() != "nan":
                        spec_dict["packaging_type"] = pkg_val
                        stats["sister_packaging_types_added"] += 1

                # 2. Packaging material
                if not spec_dict.get("packaging_material") and "packaging material" in u_dict:
                    mat_val = u_dict["packaging material"]
                    mats = [m.strip().capitalize() for m in re.split(r'[,;]', mat_val) if m.strip()]
                    if mats:
                        spec_dict["packaging_material"] = mats
                        stats["sister_packaging_materials_added"] += 1

                # 3. Recyclable packaging
                if u_dict.get("recyclable packaging", "").lower() == "yes":
                    existing_recyc = any(o.get("attribute") == "recyclable_packaging" for o in cur_other)
                    if not existing_recyc:
                        cur_other.append({"attribute": "recyclable_packaging", "value": "Yes"})
                        stats["sister_recyclable_packaging_added"] += 1

                # 4. Certifications
                if "certifications" in u_dict:
                    cert_val = u_dict["certifications"]
                    cur_certs = {o.get("value", "").lower() for o in cur_other if o.get("attribute") == "certification"}
                    certs = [c.strip() for c in re.split(r'[,;]', cert_val) if c.strip()]
                    added_any = False
                    for c in certs:
                        if c.lower() not in cur_certs:
                            cur_other.append({"attribute": "certification", "value": c})
                            added_any = True
                    if added_any:
                        stats["sister_certifications_added"] += 1

                # 5. Preparation state
                if "preparation state" in u_dict:
                    p_state = u_dict["preparation state"].strip()
                    existing_prep = any(o.get("attribute") == "preparation_state" for o in cur_other)
                    if not existing_prep and p_state:
                        cur_other.append({"attribute": "preparation_state", "value": p_state.capitalize()})
                        stats["sister_preparation_states_added"] += 1

                # 6. Finish (for cosmetics)
                if "finish" in u_dict:
                    fin_val = u_dict["finish"].strip()
                    existing_fin = any(o.get("attribute") == "finish" for o in cur_other)
                    if not existing_fin and fin_val:
                        cur_other.append({"attribute": "finish", "value": fin_val.capitalize()})
                        stats["sister_finishes_added"] += 1

                # 7. Application area
                app_val = u_dict.get("application area") or u_dict.get("area of use")
                if app_val and not spec_dict.get("application_area"):
                    areas = [a.strip().capitalize() for a in re.split(r'[,;]', app_val) if a.strip()]
                    if areas:
                        spec_dict["application_area"] = areas
                        stats["sister_application_areas_added"] += 1

        spec_dict["other"] = cur_other
        df.at[idx, "product_specifications"] = json.dumps(spec_dict)

        # 8. Nutritional Information from Sister Product
        if "nutritional_information" not in dnp:
            nut_dict = json.loads(df.at[idx, "nutritional_information"])
            if not nut_dict.get("per_100g"):
                for u in cand_rows:
                    raw_nut = str(u.get("Nutritional Information", ""))
                    if pd.notna(raw_nut) and raw_nut.strip() not in ["{}", "nan", ""]:
                        try:
                            parsed = json.loads(raw_nut)
                            if parsed and "nutrients" in parsed:
                                per_100g_dict = {}
                                per_serv_dict = {}
                                for nut_name, val_dict in parsed["nutrients"].items():
                                    k_norm = normalize_nutrient_key(nut_name)
                                    val_100 = parse_num(val_dict.get("per_100g"))
                                    val_serv = parse_num(val_dict.get("per_serving"))
                                    if val_100 is not None:
                                        per_100g_dict[k_norm] = val_100
                                    if val_serv is not None:
                                        per_serv_dict[k_norm] = val_serv
                                if per_100g_dict:
                                    nut_dict["per_100g"] = per_100g_dict
                                    if per_serv_dict:
                                        nut_dict["per_serving"] = per_serv_dict
                                    df.at[idx, "nutritional_information"] = json.dumps(nut_dict)
                                    stats["sister_nutritional_profiles_added"] += 1
                                    break
                        except:
                            pass

    print("\nApplied V5 Cross-Catalog Enhancements:")
    for k, v in stats.items():
        print(f"  {k}: {v}")

    # Integrity verifications
    df_base = pd.read_csv(base_path)
    for c in ["online_name", "short_description", "long_description"]:
        diffs = (df[c] != df_base[c]).sum()
        assert diffs == 0, f"Column {c} changed! Expected 0 diffs, got {diffs}."
    print("\nVERIFIED: Text columns 100% complete and identical to proven baseline!")

    empty_dim = json.dumps({"height": "", "width": "", "depth": "", "unit": ""})
    for val in df["dimensions"]:
        assert val == empty_dim, f"Non-empty dimension found: {val}"
    print("VERIFIED: Dimensions 100% clean empty scaffold!")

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
    out_path = "submissions/submission_v5_cross_catalog_crlf_bom.csv"
    df.to_csv(out_path, index=False, lineterminator="\r\n", encoding="utf-8-sig")
    print("\nSaved V5 submission to:", out_path)

    with open(out_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    print("Physical lines:", len(lines))
    assert len(lines) == 1158

    is_valid, errs = validate_submission_df(df, expected_ids=sample_ids)
    print("Schema Validation:", "PASSED" if is_valid else "FAILED")
    assert is_valid, f"Validation errors: {errs}"

    win_download = "/mnt/c/Users/ASUS/Downloads/dischem_submission_v5_ready.csv"
    shutil.copyfile(out_path, win_download)
    print("Copied to Windows Downloads:", win_download)

if __name__ == "__main__":
    build_v5()
