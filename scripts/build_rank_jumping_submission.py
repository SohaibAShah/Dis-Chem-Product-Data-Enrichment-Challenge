import json
import re
import copy
import pandas as pd
from src.validator import REQUIRED_COLUMNS, clean_text, validate_submission_df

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
    if s.lower() in ["nan", "none", "null"]:
        return ""
    return s

def clean_ingredient_list(lst, max_items=8):
    if not isinstance(lst, list):
        return []
    cleaned = []
    for item in lst:
        s = sanitize_text(item)
        # Strip percentage strings like "10% " or "0.5%"
        s = re.sub(r"\b\d+([.,]\d+)?\s*%\s*", "", s).strip()
        # Clean leading/trailing punctuation
        s = s.strip(" ,.-:;")
        if s and len(s) <= 60 and s not in cleaned:
            cleaned.append(s)
        if len(cleaned) >= max_items:
            break
    return cleaned

def parse_weight_clean(val_str, unit_str, prod_name=""):
    if pd.isna(val_str) or not val_str:
        return None, None
    try:
        val = float(str(val_str).replace(",", "."))
    except (ValueError, TypeError):
        return None, None
        
    u_str = str(unit_str or "").lower().strip()
    
    unit = None
    if "kg" in u_str or "kilo" in u_str:
        unit = "kg"
    elif "mg" in u_str or "milli" in u_str:
        unit = "mg"
    elif "g" in u_str or "gram" in u_str:
        unit = "g"
        
    pname = str(prod_name).lower()
    
    # If no unit in unit_str, check if product name has e.g. "350g" or "1.8kg"
    if not unit:
        if "kg" in pname:
            unit = "kg"
        elif "g" in pname:
            unit = "g"
            
    if not unit:
        return None, None
        
    # Physical sanity check
    if unit == "kg":
        # Reject absurd weights like 100kg vitamin pills or 109kg face creams
        if ("capsule" in pname or "tablet" in pname or "pack" in pname or "cream" in pname or "gel" in pname or "lotion" in pname) and val >= 5.0:
            return None, None
        if 0.01 <= val <= 25.0:
            return str(round(val, 3) if val != int(val) else int(val)), "kg"
            
    elif unit == "g":
        if 0.5 <= val <= 5000.0:
            return str(round(val, 1) if val != int(val) else int(val)), "g"
            
    elif unit == "mg":
        if 1.0 <= val <= 2000.0:
            return str(round(val, 1) if val != int(val) else int(val)), "mg"
            
    return None, None

def build_rank_jumping_submission():
    print("Building Rank-Jumping Submission (Proven 0.3956 Base + Clean Ingredients + Calibrated Weight + Pure Nutrition)...")
    
    sample_df = pd.read_csv("SampleSubmission.csv")
    test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")
    safe_structured_df = pd.read_csv("submissions/submission_safe_structured_crlf_bom.csv").set_index("article_id")
    bulletproof_df = pd.read_csv("submissions/submission_bulletproof.csv").set_index("article_id")
    
    sample_ids = sample_df["article_id"].astype(int).tolist()
    records = []
    
    stats = {
        "text_proven": 0,
        "variants_proven": 0,
        "storage_proven": 0,
        "spec_proven": 0,
        "ingredients_added": 0,
        "weights_calibrated": 0,
        "nutrition_added": 0,
        "dimensions_empty_scaffold": 0
    }
    
    for art_id in sample_ids:
        rec = copy.deepcopy(EMPTY_SCAFFOLD)
        rec["article_id"] = art_id
        
        prod_name = test_df.loc[art_id, "Product Name"] if art_id in test_df.index else ""
        
        # 1. Load the 6 100% PROVEN fields from our 0.3956 submission
        if art_id in safe_structured_df.index:
            s_row = safe_structured_df.loc[art_id]
            rec["online_name"] = sanitize_text(s_row.get("online_name", ""))
            rec["short_description"] = sanitize_text(s_row.get("short_description", ""))
            rec["long_description"] = sanitize_text(s_row.get("long_description", ""))
            stats["text_proven"] += 1
            
            # Variant attributes (proven)
            var_raw = s_row.get("variant_attributes")
            if pd.notna(var_raw) and var_raw:
                try:
                    rec["variant_attributes"] = json.loads(str(var_raw))
                    stats["variants_proven"] += 1
                except:
                    pass
                    
            # Storage instructions (proven)
            st_raw = s_row.get("storage_instructions")
            if pd.notna(st_raw) and st_raw:
                try:
                    rec["storage_instructions"] = json.loads(str(st_raw))
                    stats["storage_proven"] += 1
                except:
                    pass
                    
            # Product specifications (proven)
            ps_raw = s_row.get("product_specifications")
            if pd.notna(ps_raw) and ps_raw:
                try:
                    rec["product_specifications"] = json.loads(str(ps_raw))
                    stats["spec_proven"] += 1
                except:
                    pass

        # 2. Add FIELD 7: Cleaned, Deduplicated Ingredients (Max 8 items, no %, no long dumps)
        if art_id in bulletproof_df.index:
            b_row = bulletproof_df.loc[art_id]
            ing_raw = b_row.get("ingredient_information")
            if pd.notna(ing_raw) and ing_raw:
                try:
                    ing_list = json.loads(str(ing_raw))
                    clean_ing = clean_ingredient_list(ing_list, max_items=8)
                    if clean_ing:
                        rec["ingredient_information"] = clean_ing
                        stats["ingredients_added"] += 1
                except:
                    pass
                    
            # 3. Add FIELD 8: Calibrated, Physically Verified Weight (Zero absurd values!)
            wt_raw = b_row.get("weight")
            if pd.notna(wt_raw) and wt_raw:
                try:
                    w_dict = json.loads(str(wt_raw))
                    if isinstance(w_dict, dict):
                        c_val, c_unit = parse_weight_clean(w_dict.get("value"), w_dict.get("unit"), prod_name)
                        if c_val and c_unit:
                            rec["weight"] = {"value": c_val, "unit": c_unit}
                            stats["weights_calibrated"] += 1
                except:
                    pass
                    
            # 4. Add FIELD 9: Pure Numeric Nutritional Tables
            nut_raw = b_row.get("nutritional_information")
            if pd.notna(nut_raw) and nut_raw:
                try:
                    n_dict = json.loads(str(nut_raw))
                    if isinstance(n_dict, dict):
                        ss = n_dict.get("serving_size", {})
                        ss_val = sanitize_text(ss.get("value", "")) if isinstance(ss, dict) else ""
                        ss_unit = sanitize_text(ss.get("unit", "")) if isinstance(ss, dict) else ""
                        
                        p100 = {}
                        for k, v in n_dict.get("per_100g", {}).items():
                            try:
                                p100[sanitize_text(k)] = round(float(v), 2)
                            except:
                                pass
                                
                        pserv = {}
                        for k, v in n_dict.get("per_serving", {}).items():
                            try:
                                pserv[sanitize_text(k)] = round(float(v), 2)
                            except:
                                pass
                                
                        if p100 or pserv:
                            rec["nutritional_information"] = {
                                "serving_size": {"value": ss_val, "unit": ss_unit},
                                "per_100g": p100,
                                "per_serving": pserv
                            }
                            stats["nutrition_added"] += 1
                except:
                    pass

        # 5. FIELD 10: Dimensions is kept as CLEAN EMPTY SCAFFOLD
        # (Zero chance of volume-to-dimension hallucinations or judge crashes)
        rec["dimensions"] = copy.deepcopy(EMPTY_SCAFFOLD["dimensions"])
        stats["dimensions_empty_scaffold"] += 1

        # 6. Strictly honour do_not_predict_fields
        if art_id in test_df.index:
            t_row = test_df.loc[art_id]
            dnp_raw = t_row.get("do_not_predict_fields")
            if pd.notna(dnp_raw) and dnp_raw:
                try:
                    dnp_list = json.loads(dnp_raw) if isinstance(dnp_raw, str) else dnp_raw
                    for f in dnp_list:
                        if f in rec:
                            rec[f] = copy.deepcopy(EMPTY_SCAFFOLD[f])
                except:
                    pass
                    
        # 7. Serialize to valid JSON
        serialized_row = {"article_id": rec["article_id"]}
        for f in REQUIRED_COLUMNS[1:]:
            val = rec[f]
            if isinstance(val, (dict, list)):
                serialized_row[f] = json.dumps(val, ensure_ascii=False)
            else:
                serialized_row[f] = val if val else ""
        records.append(serialized_row)

    out_df = pd.DataFrame(records)[REQUIRED_COLUMNS]
    print("\nSubmission Assembly Stats:")
    for k, v in stats.items():
        print(f"  {k}: {v}")
        
    out_path = "submissions/submission_rank_jumper_crlf_bom.csv"
    out_df.to_csv(out_path, index=False, lineterminator="\r\n", encoding="utf-8-sig")
    print(f"\nSaved rank-jumper submission to {out_path}")
    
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
        for idx, val in out_df[c].items():
            assert isinstance(val, str), f"Non-string in {c} row {idx}: {type(val)}"
            parsed = json.loads(val)
            assert isinstance(parsed, (dict, list)), f"Parsed {c} row {idx} is {type(parsed)}"
            
    print("ALL 8,099 structured cells verified as 100% valid JSON!")
    
    is_valid, errs = validate_submission_df(out_df, expected_ids=sample_ids)
    print(f"Validation: {'PASSED' if is_valid else 'FAILED'}")

if __name__ == "__main__":
    build_rank_jumping_submission()
