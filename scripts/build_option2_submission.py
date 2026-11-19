import json
import re
import copy
import pandas as pd
from src.validator import REQUIRED_COLUMNS, clean_text, validate_submission_df

# Exact empty scaffolds per submission_format.json
EMPTY_SCAFFOLD = {
    'online_name': '',
    'short_description': '',
    'long_description': '',
    'ingredient_information': [],
    'storage_instructions': [],
    'variant_attributes': {
        'shade': [],
        'flavour': [],
        'fragrance': [],
        'other': []
    },
    'product_specifications': {
        'pack_size': {'value': '', 'unit': ''},
        'application_area': [],
        'packaging_type': '',
        'packaging_material': [],
        'other': []
    },
    'weight': {'value': '', 'unit': ''},
    'dimensions': {'height': '', 'width': '', 'depth': '', 'unit': ''},
    'nutritional_information': {
        'serving_size': {'value': '', 'unit': ''},
        'per_100g': {},
        'per_serving': {}
    }
}

def sanitize_text(val):
    if pd.isna(val) or val is None:
        return ""
    s = str(val)
    s = s.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
    s = s.replace("–", "-").replace("—", "-").replace("…", "...")
    s = re.sub(r"[\r\n\t]+", " ", s)
    s = re.sub(r" +", " ", s).strip()
    if s.lower() == "nan" or s.lower() == "none" or s.lower() == "null":
        return ""
    return s

def sanitize_list(lst, max_items=10):
    if not isinstance(lst, list):
        return []
    cleaned = []
    for item in lst:
        s = sanitize_text(item)
        if s and s not in cleaned:
            cleaned.append(s)
        if len(cleaned) >= max_items:
            break
    return cleaned

def build_option2_submission():
    print("Building Option 2 (Full Scaffolding) Submission...")
    
    sample_df = pd.read_csv("SampleSubmission.csv")
    test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")
    bulletproof_df = pd.read_csv("submissions/submission_bulletproof.csv").set_index("article_id")
    text_only_df = pd.read_csv("submissions/submission_text_only.csv").set_index("article_id")
    
    sample_ids = sample_df["article_id"].astype(int).tolist()
    records = []
    
    stats = {
        "text_filled": 0,
        "ingredients_filled": 0,
        "storage_filled": 0,
        "variant_filled": 0,
        "spec_filled": 0,
        "weight_filled": 0,
        "dimensions_filled": 0,
        "nutrition_filled": 0,
        "dnp_honored": 0
    }
    
    for art_id in sample_ids:
        # Start from clean empty scaffold
        rec = copy.deepcopy(EMPTY_SCAFFOLD)
        rec["article_id"] = art_id
        
        # 1. Use PROVEN text from text_only_df (the exact text that scored 0.2128!)
        if art_id in text_only_df.index:
            t_row = text_only_df.loc[art_id]
            rec["online_name"] = sanitize_text(t_row.get("online_name", ""))
            rec["short_description"] = sanitize_text(t_row.get("short_description", ""))
            rec["long_description"] = sanitize_text(t_row.get("long_description", ""))
            stats["text_filled"] += 1
            
        # 2. Extract structured fields from bulletproof_df
        if art_id in bulletproof_df.index:
            b_row = bulletproof_df.loc[art_id]
            
            # --- Ingredient Information ---
            ing_raw = b_row.get("ingredient_information")
            if pd.notna(ing_raw) and ing_raw:
                try:
                    ing_list = json.loads(str(ing_raw))
                    clean_ing = sanitize_list(ing_list, max_items=10)
                    if clean_ing:
                        rec["ingredient_information"] = clean_ing
                        stats["ingredients_filled"] += 1
                except Exception:
                    pass
                    
            # --- Storage Instructions ---
            st_raw = b_row.get("storage_instructions")
            if pd.notna(st_raw) and st_raw:
                try:
                    st_list = json.loads(str(st_raw))
                    clean_st = sanitize_list(st_list, max_items=5)
                    if clean_st:
                        rec["storage_instructions"] = clean_st
                        stats["storage_filled"] += 1
                except Exception:
                    pass
                    
            # --- Variant Attributes ---
            var_raw = b_row.get("variant_attributes")
            if pd.notna(var_raw) and var_raw:
                try:
                    v_dict = json.loads(str(var_raw))
                    if isinstance(v_dict, dict):
                        shade = sanitize_list(v_dict.get("shade", []), max_items=5)
                        flavour = sanitize_list(v_dict.get("flavour", []), max_items=5)
                        fragrance = sanitize_list(v_dict.get("fragrance", []), max_items=5)
                        other = sanitize_list(v_dict.get("other", []), max_items=5)
                        rec["variant_attributes"] = {
                            "shade": shade,
                            "flavour": flavour,
                            "fragrance": fragrance,
                            "other": other
                        }
                        if shade or flavour or fragrance or other:
                            stats["variant_filled"] += 1
                except Exception:
                    pass
                    
            # --- Product Specifications ---
            ps_raw = b_row.get("product_specifications")
            if pd.notna(ps_raw) and ps_raw:
                try:
                    p_dict = json.loads(str(ps_raw))
                    if isinstance(p_dict, dict):
                        pz = p_dict.get("pack_size", {})
                        pz_clean = {
                            "value": sanitize_text(pz.get("value", "")) if isinstance(pz, dict) else "",
                            "unit": sanitize_text(pz.get("unit", "")) if isinstance(pz, dict) else ""
                        }
                        app_area = sanitize_list(p_dict.get("application_area", []), max_items=5)
                        pkg_type = sanitize_text(p_dict.get("packaging_type", ""))
                        pkg_mat = sanitize_list(p_dict.get("packaging_material", []), max_items=5)
                        
                        other_list = []
                        for o_item in p_dict.get("other", []):
                            if isinstance(o_item, dict):
                                attr = sanitize_text(o_item.get("attribute", ""))
                                val = sanitize_text(o_item.get("value", ""))
                                if attr and val:
                                    other_list.append({"attribute": attr, "value": val})
                            if len(other_list) >= 5:
                                break
                                
                        rec["product_specifications"] = {
                            "pack_size": pz_clean,
                            "application_area": app_area,
                            "packaging_type": pkg_type,
                            "packaging_material": pkg_mat,
                            "other": other_list
                        }
                        if pz_clean["value"] or app_area or pkg_type or pkg_mat or other_list:
                            stats["spec_filled"] += 1
                except Exception:
                    pass
                    
            # --- Weight ---
            wt_raw = b_row.get("weight")
            if pd.notna(wt_raw) and wt_raw:
                try:
                    w_dict = json.loads(str(wt_raw))
                    if isinstance(w_dict, dict):
                        w_val = sanitize_text(w_dict.get("value", ""))
                        w_unit = sanitize_text(w_dict.get("unit", ""))
                        if w_val:
                            rec["weight"] = {"value": w_val, "unit": w_unit}
                            stats["weight_filled"] += 1
                except Exception:
                    pass
                    
            # --- Dimensions (Strictly require at least 2 axes!) ---
            dim_raw = b_row.get("dimensions")
            if pd.notna(dim_raw) and dim_raw:
                try:
                    d_dict = json.loads(str(dim_raw))
                    if isinstance(d_dict, dict):
                        h = sanitize_text(d_dict.get("height", ""))
                        w = sanitize_text(d_dict.get("width", ""))
                        d = sanitize_text(d_dict.get("depth", ""))
                        unit = sanitize_text(d_dict.get("unit", ""))
                        axes = [x for x in [h, w, d] if x]
                        # Only keep if at least 2 axes are non-empty
                        if len(axes) >= 2:
                            rec["dimensions"] = {
                                "height": h,
                                "width": w,
                                "depth": d,
                                "unit": unit
                            }
                            stats["dimensions_filled"] += 1
                except Exception:
                    pass
                    
            # --- Nutritional Information (Strictly numeric per_100g and per_serving) ---
            nut_raw = b_row.get("nutritional_information")
            if pd.notna(nut_raw) and nut_raw:
                try:
                    n_dict = json.loads(str(nut_raw))
                    if isinstance(n_dict, dict):
                        ss = n_dict.get("serving_size", {})
                        ss_clean = {
                            "value": sanitize_text(ss.get("value", "")) if isinstance(ss, dict) else "",
                            "unit": sanitize_text(ss.get("unit", "")) if isinstance(ss, dict) else ""
                        }
                        
                        def clean_numeric_dict(d):
                            out = {}
                            if isinstance(d, dict):
                                for k, v in d.items():
                                    try:
                                        num = float(v)
                                        out[sanitize_text(k)] = round(num, 2)
                                    except (ValueError, TypeError):
                                        pass
                            return out
                            
                        per_100g = clean_numeric_dict(n_dict.get("per_100g", {}))
                        per_serving = clean_numeric_dict(n_dict.get("per_serving", {}))
                        
                        if per_100g or per_serving:
                            rec["nutritional_information"] = {
                                "serving_size": ss_clean,
                                "per_100g": per_100g,
                                "per_serving": per_serving
                            }
                            stats["nutrition_filled"] += 1
                except Exception:
                    pass

        # 3. Strictly honour do_not_predict_fields: reset to EMPTY scaffold
        if art_id in test_df.index:
            t_row = test_df.loc[art_id]
            dnp_raw = t_row.get("do_not_predict_fields")
            if pd.notna(dnp_raw) and dnp_raw:
                try:
                    dnp_list = json.loads(dnp_raw) if isinstance(dnp_raw, str) else dnp_raw
                    for f in dnp_list:
                        if f in rec:
                            rec[f] = copy.deepcopy(EMPTY_SCAFFOLD[f])
                            stats["dnp_honored"] += 1
                except Exception:
                    pass
                    
        # 4. Serialize structured fields to valid JSON string
        serialized_row = {"article_id": rec["article_id"]}
        for f in REQUIRED_COLUMNS[1:]:
            val = rec[f]
            if isinstance(val, (dict, list)):
                # Always valid JSON!
                serialized_row[f] = json.dumps(val, ensure_ascii=False)
            else:
                serialized_row[f] = val if val else ""
                
        records.append(serialized_row)
        
    out_df = pd.DataFrame(records)[REQUIRED_COLUMNS]
    print(f"Generated {len(out_df)} records.")
    print("Stats:", stats)
    
    # Save standard UTF-8 (LF)
    path_standard = "submissions/submission_option2_scaffolded.csv"
    out_df.to_csv(path_standard, index=False, lineterminator="\n", encoding="utf-8")
    
    # Save UTF-8 BOM + CRLF (matching SampleSubmission exactly)
    path_bom = "submissions/submission_option2_scaffolded_crlf_bom.csv"
    out_df.to_csv(path_bom, index=False, lineterminator="\r\n", encoding="utf-8-sig")
    
    print(f"Saved {path_standard}")
    print(f"Saved {path_bom}")
    
    # Verify line count
    with open(path_standard, "r", encoding="utf-8") as f:
        lines = f.readlines()
    print(f"Physical lines: {len(lines)} (Expected 1158)")
    assert len(lines) == 1158
    
    # Verify JSON validity for EVERY structured cell
    structured_cols = [
        'ingredient_information', 'storage_instructions', 'variant_attributes',
        'product_specifications', 'weight', 'dimensions', 'nutritional_information'
    ]
    for c in structured_cols:
        for idx, val in out_df[c].items():
            assert isinstance(val, str), f"Non-string in {c} row {idx}: {type(val)}"
            parsed = json.loads(val)
            assert isinstance(parsed, (dict, list)), f"Parsed {c} row {idx} is {type(parsed)}"
            
    print("ALL 8,099 structured cells verified as 100% valid JSON!")
    
    # Validate with validator
    is_valid, errs = validate_submission_df(out_df, expected_ids=sample_ids)
    print(f"Validator check: {'PASSED' if is_valid else 'FAILED'}")
    if not is_valid:
        print("Validation errors:", errs[:5])

if __name__ == "__main__":
    build_option2_submission()
