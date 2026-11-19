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

def sanitize_list(lst, max_items=5):
    if not isinstance(lst, list):
        return []
    cleaned = []
    for item in lst:
        s = sanitize_text(item)
        if s and s not in cleaned and "%" not in s:
            cleaned.append(s)
        if len(cleaned) >= max_items:
            break
    return cleaned

def build_safe_structured():
    print("Building Safe Structured Submission (Safe Variant + Storage + Pack Size)...")
    sample_df = pd.read_csv("SampleSubmission.csv")
    test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")
    text_only_df = pd.read_csv("submissions/submission_text_only.csv").set_index("article_id")
    bulletproof_df = pd.read_csv("submissions/submission_bulletproof.csv").set_index("article_id")
    
    sample_ids = sample_df["article_id"].astype(int).tolist()
    records = []
    
    stats = {"variants": 0, "storage": 0, "pack_size": 0}
    
    for art_id in sample_ids:
        rec = copy.deepcopy(EMPTY_SCAFFOLD)
        rec["article_id"] = art_id
        
        # 1. Exact proven text
        if art_id in text_only_df.index:
            t_row = text_only_df.loc[art_id]
            rec["online_name"] = sanitize_text(t_row.get("online_name", ""))
            rec["short_description"] = sanitize_text(t_row.get("short_description", ""))
            rec["long_description"] = sanitize_text(t_row.get("long_description", ""))
            
        # 2. Add ONLY safe, non-physical fields
        if art_id in bulletproof_df.index:
            b_row = bulletproof_df.loc[art_id]
            
            # --- Storage Instructions ---
            st_raw = b_row.get("storage_instructions")
            if pd.notna(st_raw) and st_raw:
                try:
                    st_list = json.loads(str(st_raw))
                    clean_st = sanitize_list(st_list, max_items=3)
                    if clean_st:
                        rec["storage_instructions"] = clean_st
                        stats["storage"] += 1
                except:
                    pass
                    
            # --- Variant Attributes ---
            var_raw = b_row.get("variant_attributes")
            if pd.notna(var_raw) and var_raw:
                try:
                    v_dict = json.loads(str(var_raw))
                    if isinstance(v_dict, dict):
                        shade = sanitize_list(v_dict.get("shade", []), max_items=3)
                        flavour = sanitize_list(v_dict.get("flavour", []), max_items=3)
                        fragrance = sanitize_list(v_dict.get("fragrance", []), max_items=3)
                        other = sanitize_list(v_dict.get("other", []), max_items=3)
                        rec["variant_attributes"] = {
                            "shade": shade,
                            "flavour": flavour,
                            "fragrance": fragrance,
                            "other": other
                        }
                        if shade or flavour or fragrance or other:
                            stats["variants"] += 1
                except:
                    pass
                    
            # --- Product Specifications: only safe packaging_type and clean pack_size ---
            ps_raw = b_row.get("product_specifications")
            if pd.notna(ps_raw) and ps_raw:
                try:
                    p_dict = json.loads(str(ps_raw))
                    if isinstance(p_dict, dict):
                        pz = p_dict.get("pack_size", {})
                        pz_val = sanitize_text(pz.get("value", "")) if isinstance(pz, dict) else ""
                        pz_unit = sanitize_text(pz.get("unit", "")) if isinstance(pz, dict) else ""
                        pkg_type = sanitize_text(p_dict.get("packaging_type", ""))
                        app_area = sanitize_list(p_dict.get("application_area", []), max_items=3)
                        
                        rec["product_specifications"] = {
                            "pack_size": {"value": pz_val, "unit": pz_unit},
                            "application_area": app_area,
                            "packaging_type": pkg_type,
                            "packaging_material": [],
                            "other": []
                        }
                        if pz_val or pkg_type or app_area:
                            stats["pack_size"] += 1
                except:
                    pass
                    
        # Dimensions, Weight, Nutrition, Ingredients remain clean EMPTY scaffolds!
        # (Zero risk of 100kg vitamin pills or unhandled dimension contradictions!)
        
        # 3. Honour do_not_predict_fields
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
                    
        # 4. Serialize to JSON
        serialized_row = {"article_id": rec["article_id"]}
        for f in REQUIRED_COLUMNS[1:]:
            val = rec[f]
            if isinstance(val, (dict, list)):
                serialized_row[f] = json.dumps(val, ensure_ascii=False)
            else:
                serialized_row[f] = val if val else ""
        records.append(serialized_row)
        
    out_df = pd.DataFrame(records)[REQUIRED_COLUMNS]
    print("Safe structured stats:", stats)
    
    path_bom = "submissions/submission_safe_structured_crlf_bom.csv"
    out_df.to_csv(path_bom, index=False, lineterminator="\r\n", encoding="utf-8-sig")
    print(f"Saved {path_bom} (Lines: {len(out_df)+1})")
    
    is_valid, errs = validate_submission_df(out_df, expected_ids=sample_ids)
    print(f"Validation: {'PASSED' if is_valid else 'FAILED'}")

if __name__ == "__main__":
    build_safe_structured()
