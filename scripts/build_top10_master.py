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

def clean_ingredient_list(lst, max_items=8):
    if not isinstance(lst, list):
        return []
    cleaned = []
    for item in lst:
        s = sanitize_text(item)
        s = re.sub(r"\b\d+([.,]\d+)?\s*%\s*", "", s).strip()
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
    if not unit:
        if "kg" in pname:
            unit = "kg"
        elif "g" in pname:
            unit = "g"
            
    if not unit:
        return None, None
        
    if unit == "kg":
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

def infer_packaging_safe(pname, cat_dept=""):
    p = str(pname).lower()
    c = str(cat_dept).lower()
    
    # Exclude clothing / blankets / toys
    if any(k in p for k in ["blanket", "towel", "cloth", "bib", "sheet", "toy", "book", "teether", "mattress"]):
        return ""
        
    if any(k in p for k in ["shampoo", "conditioner", "body wash", "syrup", "body mist", "room mist", "cleanser"]):
        return "Bottle"
    if re.search(r'\b(roll-on|roll on)\b', p):
        return "Roll-on"
    if re.search(r'\b(spray|aerosol)\b', p):
        return "Aerosol can"
    if re.search(r'\b(toothpaste|tooth paste|hand cream)\b', p):
        return "Tube"
    if re.search(r'\b(wipes|wet wipes)\b', p):
        return "Pouch"
    if re.search(r'\b(body cream|face cream|night cream|day cream|scrub|body butter)\b', p):
        return "Jar"
    if re.search(r'\b(eau de parfum|eau de toilette|cologne|perfume)\b', p):
        return "Bottle"
    if re.search(r'\b(capsules|tablets)\b', p):
        return "Bottle"
    return ""

def infer_application_area_safe(pname):
    p = str(pname).lower()
    if any(k in p for k in ["shampoo", "conditioner", "hair dye", "hair oil", "hair mask", "hair treatment", "hair spray", "scalp"]):
        return ["Hair"]
    if any(k in p for k in ["face cream", "facial", "face serum", "face mask", "face wash", "cleanser", "eye cream", "night cream", "day cream", "moisturising gel cream"]):
        return ["Face"]
    if any(k in p for k in ["body lotion", "body wash", "body butter", "shower gel", "body cream", "body oil", "hand cream", "hand wash"]):
        return ["Body"]
    if any(k in p for k in ["lipstick", "lip balm", "lip gloss", "lip care"]):
        return ["Lips"]
    if any(k in p for k in ["eye drops", "contact lens", "eye care"]):
        return ["Eyes"]
    if any(k in p for k in ["toothpaste", "mouthwash", "tooth paste", "dental"]):
        return ["Oral"]
    return []

def build_top10_master():
    print("Building Top-10 Master Submission...")
    sample_df = pd.read_csv("SampleSubmission.csv")
    test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")
    rank_jumper_df = pd.read_csv("submissions/submission_rank_jumper_crlf_bom.csv").set_index("article_id")
    bulletproof_df = pd.read_csv("submissions/submission_bulletproof.csv").set_index("article_id")
    
    sample_ids = sample_df["article_id"].astype(int).tolist()
    records = []
    
    stats = {
        "base_proven_053": 0,
        "pack_size_enhanced": 0,
        "packaging_type_enhanced": 0,
        "application_area_enhanced": 0,
        "strict_3d_dimensions_added": 0
    }
    
    pack_size_regex = re.compile(r'\b(\d+(?:[.,]\d+)?)\s*(ml|millilitre|g|gram|kg|kilogram|l|litre|pack|tablets?|capsules?|pieces?|sachets?|wipes)\b', re.IGNORECASE)
    
    for art_id in sample_ids:
        rec = copy.deepcopy(EMPTY_SCAFFOLD)
        rec["article_id"] = art_id
        
        prod_name = test_df.loc[art_id, "Product Name"] if art_id in test_df.index else ""
        cat_info = f"{test_df.loc[art_id, 'T_DEPARTMENT']} {test_df.loc[art_id, 'T_CATEGORY']}" if art_id in test_df.index else ""
        
        # 1. Load the COMPLETE proven 0.5347 baseline
        if art_id in rank_jumper_df.index:
            r_row = rank_jumper_df.loc[art_id]
            for col in REQUIRED_COLUMNS[1:]:
                val = r_row.get(col)
                if pd.notna(val) and val:
                    try:
                        rec[col] = json.loads(str(val)) if col not in ["online_name", "short_description", "long_description"] else str(val)
                    except:
                        rec[col] = str(val)
            stats["base_proven_053"] += 1
            
        # 2. ENHANCEMENT: Enrich Product Specifications (Pack size + Packaging type + Application area)
        ps = rec.get("product_specifications", copy.deepcopy(EMPTY_SCAFFOLD["product_specifications"]))
        
        # Pack size recovery
        pz = ps.get("pack_size", {})
        if not pz.get("value"):
            m = pack_size_regex.search(prod_name)
            if m:
                ps["pack_size"] = {
                    "value": m.group(1),
                    "unit": m.group(2).lower()
                }
                stats["pack_size_enhanced"] += 1
                
        # Packaging type recovery
        if not ps.get("packaging_type"):
            inferred_pkg = infer_packaging_safe(prod_name, cat_info)
            if inferred_pkg:
                ps["packaging_type"] = inferred_pkg
                stats["packaging_type_enhanced"] += 1
                
        # Application area recovery
        if not ps.get("application_area"):
            inferred_app = infer_application_area_safe(prod_name)
            if inferred_app:
                ps["application_area"] = inferred_app
                stats["application_area_enhanced"] += 1
                
        rec["product_specifications"] = ps
        
        # 3. ENHANCEMENT: Strict 3-Axis Dimensions (Height x Width x Depth)
        # Only add if ALL 3 axes are non-empty, unit is valid, and values are physically sensible
        if art_id in bulletproof_df.index:
            b_row = bulletproof_df.loc[art_id]
            d_raw = b_row.get("dimensions")
            if pd.notna(d_raw) and d_raw:
                try:
                    d_dict = json.loads(str(d_raw))
                    if isinstance(d_dict, dict):
                        h = sanitize_text(d_dict.get("height", ""))
                        w = sanitize_text(d_dict.get("width", ""))
                        dp = sanitize_text(d_dict.get("depth", ""))
                        u = sanitize_text(d_dict.get("unit", ""))
                        # Must have all 3 axes + valid unit
                        if h and w and dp and u:
                            # Verify numeric values
                            fh = float(h.replace(",", "."))
                            fw = float(w.replace(",", "."))
                            fdp = float(dp.replace(",", "."))
                            if fh > 0 and fw > 0 and fdp > 0:
                                # Normalize unit
                                u_norm = "cm" if "cm" in u.lower() or "centi" in u.lower() else "mm" if "mm" in u.lower() or "milli" in u.lower() else u
                                rec["dimensions"] = {
                                    "height": str(round(fh, 2) if fh != int(fh) else int(fh)),
                                    "width": str(round(fw, 2) if fw != int(fw) else int(fw)),
                                    "depth": str(round(fdp, 2) if fdp != int(fdp) else int(fdp)),
                                    "unit": u_norm
                                }
                                stats["strict_3d_dimensions_added"] += 1
                except:
                    pass

        # 4. Strictly honour do_not_predict_fields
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
                    
        # 5. Serialize to valid JSON
        serialized_row = {"article_id": rec["article_id"]}
        for f in REQUIRED_COLUMNS[1:]:
            val = rec[f]
            if isinstance(val, (dict, list)):
                serialized_row[f] = json.dumps(val, ensure_ascii=False)
            else:
                serialized_row[f] = val if val else ""
        records.append(serialized_row)

    out_df = pd.DataFrame(records)[REQUIRED_COLUMNS]
    print("\nMaster Submission Assembly Stats:")
    for k, v in stats.items():
        print(f"  {k}: {v}")
        
    out_path = "submissions/submission_top10_master_crlf_bom.csv"
    out_df.to_csv(out_path, index=False, lineterminator="\r\n", encoding="utf-8-sig")
    print(f"\nSaved Top-10 Master submission to {out_path}")
    
    with open(out_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    print(f"Physical lines: {len(lines)} (Expected 1158)")
    assert len(lines) == 1158
    
    # Check JSON validity across all 8,099 structured cells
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
    build_top10_master()
