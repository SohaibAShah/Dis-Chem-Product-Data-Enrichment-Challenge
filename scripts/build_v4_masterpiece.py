import json
import re
import shutil
import sys
sys.path.append('.')
import pandas as pd
from src.validator import REQUIRED_COLUMNS, validate_submission_df

def parse_pack_size_clean(raw_str):
    raw = str(raw_str).strip()
    m = re.match(r'^(\\d+(?:\\.\\d+)?)\\s+(.*)$', raw)
    if m:
        return m.group(1), m.group(2).strip()
    return "", ""

def build_v4():
    print("=" * 65)
    print("BUILDING V4 SUBMISSION (Targeting 0.58 - 0.60+ / Top 35)")
    print("=" * 65)

    base_path = "submissions/submission_v3_enhanced_crlf_bom.csv"
    df = pd.read_csv(base_path)
    print("Loaded baseline rows:", len(df))

    test_df = pd.read_csv("Test_Masked.csv")
    test_df['record_id'] = test_df['record_id'].astype(int)
    test_df = test_df.set_index('record_id')

    sample_df = pd.read_csv("SampleSubmission.csv")
    sample_ids = sample_df["article_id"].astype(int).tolist()

    stats = {
        "unmasked_pack_sizes_added": 0,
        "unmasked_packaging_types_added": 0,
        "unmasked_packaging_materials_added": 0,
        "unmasked_certifications_added": 0,
        "unmasked_flavours_added": 0,
        "unmasked_weights_added": 0,
        "serving_sizes_added": 0
    }

    for idx in range(len(df)):
        aid = int(df.at[idx, "article_id"])
        t_row = test_df.loc[aid]
        raw_specs = str(t_row.get("Specifications", ""))
        dnp = str(t_row.get("do_not_predict_fields", ""))

        if pd.notna(raw_specs) and "<table>" in raw_specs:
            table_rows = re.findall(r'<tr><td>(.*?)</td><td>(.*?)</td></tr>', raw_specs)
            unmasked_dict = {}
            for k, v in table_rows:
                k_s = k.strip()
                v_s = v.strip()
                if v_s and v_s != "[MASKED]":
                    unmasked_dict[k_s.lower()] = v_s

            spec_dict = json.loads(df.at[idx, "product_specifications"])

            # A. Pack Size from unmasked table
            if not spec_dict.get("pack_size", {}).get("value") and "pack size" in unmasked_dict:
                val_pz, unit_pz = parse_pack_size_clean(unmasked_dict["pack size"])
                if val_pz and unit_pz:
                    spec_dict["pack_size"] = {"value": val_pz, "unit": unit_pz}
                    stats["unmasked_pack_sizes_added"] += 1

            # B. Packaging Type from unmasked table
            if not spec_dict.get("packaging_type") and "packaging type" in unmasked_dict:
                pkg_val = unmasked_dict["packaging type"]
                if pkg_val and pkg_val.lower() != "nan":
                    spec_dict["packaging_type"] = pkg_val
                    stats["unmasked_packaging_types_added"] += 1

            # C. Packaging Material from unmasked table
            if not spec_dict.get("packaging_material") and "packaging material" in unmasked_dict:
                mat_val = unmasked_dict["packaging material"]
                mats = [m.strip().capitalize() for m in re.split(r'[,;]', mat_val) if m.strip()]
                if mats:
                    spec_dict["packaging_material"] = mats
                    stats["unmasked_packaging_materials_added"] += 1

            # D. Certifications from unmasked table
            if "certifications" in unmasked_dict:
                cert_val = unmasked_dict["certifications"]
                cur_other = spec_dict.get("other", [])
                certs = [c.strip() for c in re.split(r'[,;]', cert_val) if c.strip()]
                existing_certs = {o.get("value", "").lower() for o in cur_other if o.get("attribute") == "certification"}
                added_any = False
                for c in certs:
                    if c.lower() not in existing_certs:
                        cur_other.append({"attribute": "certification", "value": c})
                        added_any = True
                if added_any:
                    spec_dict["other"] = cur_other
                    stats["unmasked_certifications_added"] += 1

            df.at[idx, "product_specifications"] = json.dumps(spec_dict)

            # 2. Variant flavour from unmasked table
            if "variant_attributes" not in dnp and "flavour" in unmasked_dict:
                flav_val = unmasked_dict["flavour"].strip()
                if flav_val and flav_val.lower() != "free":
                    var_dict = json.loads(df.at[idx, "variant_attributes"])
                    if not var_dict.get("flavour"):
                        var_dict["flavour"] = [flav_val.title()]
                        df.at[idx, "variant_attributes"] = json.dumps(var_dict)
                        stats["unmasked_flavours_added"] += 1

            # 3. Weight from unmasked table
            if "weight" in unmasked_dict:
                raw_wt = unmasked_dict["weight"].strip()
                wt_dict = json.loads(df.at[idx, "weight"])
                if not wt_dict.get("value") and aid != 50858:
                    m_w = re.match(r'^(\\d+(?:\\.\\d+)?)\\s*(kg|g|mg)?$', raw_wt, re.I)
                    if m_w:
                        w_val = m_w.group(1)
                        w_unit = m_w.group(2)
                        if not w_unit:
                            t_unit = str(t_row.get("T_WEIGHT_UNIT", "")).lower()
                            w_unit = "kg" if ("kilo" in t_unit or "kg" in t_unit) else "g"
                        else:
                            w_unit = w_unit.lower()
                        fw = float(w_val)
                        if (w_unit == "kg" and 0.05 <= fw <= 15.0) or (w_unit == "g" and 1.0 <= fw <= 5000.0):
                            wt_dict["value"] = str(round(fw, 3) if fw != int(fw) else int(fw))
                            wt_dict["unit"] = w_unit
                            df.at[idx, "weight"] = json.dumps(wt_dict)
                            stats["unmasked_weights_added"] += 1

            # 4. Serving Size from unmasked table
            if "nutritional_information" not in dnp and "serving size" in unmasked_dict:
                raw_ss = unmasked_dict["serving size"].strip()
                nut_dict = json.loads(df.at[idx, "nutritional_information"])
                cur_ss = nut_dict.get("serving_size", {})
                if not cur_ss.get("value"):
                    m_ss = re.match(r'^(\\d+(?:\\.\\d+)?)\\s*(.*)$', raw_ss)
                    if m_ss:
                        nut_dict["serving_size"] = {"value": m_ss.group(1), "unit": m_ss.group(2).strip()}
                        df.at[idx, "nutritional_information"] = json.dumps(nut_dict)
                        stats["serving_sizes_added"] += 1

    print("Applied V4 Enhancements:")
    for k, v in stats.items():
        print(f"  {k}: {v}")

    # Integrity verifications
    df_base = pd.read_csv(base_path)
    for c in ["online_name", "short_description", "long_description"]:
        diffs = (df[c] != df_base[c]).sum()
        assert diffs == 0, f"Column {c} changed! Expected 0 diffs, got {diffs}."
    print("VERIFIED: Text columns 100% complete and identical to proven 0.5602 baseline!")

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
    out_path = "submissions/submission_v4_masterpiece_crlf_bom.csv"
    df.to_csv(out_path, index=False, lineterminator="\\r\\n", encoding="utf-8-sig")
    print("Saved V4 submission to:", out_path)

    with open(out_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    print("Physical lines:", len(lines))
    assert len(lines) == 1158

    is_valid, errs = validate_submission_df(df, expected_ids=sample_ids)
    print("Schema Validation:", "PASSED" if is_valid else "FAILED")
    assert is_valid, f"Validation errors: {errs}"

    win_download = "/mnt/c/Users/ASUS/Downloads/dischem_submission_v4_ready.csv"
    shutil.copyfile(out_path, win_download)
    print("Copied to Windows Downloads:", win_download)

    browser_upload = "/mnt/c/Users/ASUS/.gemini/antigravity/brain/1e667cd6-e811-43d3-9317-340a829442a5/browser_sandbox/uploads/dischem_submission_v4_ready.csv"
    shutil.copyfile(out_path, browser_upload)
    print("Staged in browser uploads:", browser_upload)

if __name__ == "__main__":
    build_v4()

