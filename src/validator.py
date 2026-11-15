import json
import re
import pandas as pd
from typing import Dict, List, Any, Tuple

REQUIRED_COLUMNS = [
    "article_id",
    "online_name",
    "short_description",
    "long_description",
    "ingredient_information",
    "storage_instructions",
    "variant_attributes",
    "product_specifications",
    "weight",
    "dimensions",
    "nutritional_information"
]

def clean_text(val: Any) -> str:
    if val is None or pd.isna(val):
        return ""
    s = str(val)
    s = re.sub(r"[\r\n\t]+", " ", s)
    s = re.sub(r" +", " ", s)
    return s.strip()

def normalize_variant_attributes(val: Any) -> Any:
    if val is None or pd.isna(val) or val == "":
        return None
    try:
        obj = json.loads(str(val)) if isinstance(val, str) else val
        if not isinstance(obj, dict):
            return None
        res = {
            "shade": [clean_text(x) for x in obj.get("shade", []) if clean_text(x)],
            "flavour": [clean_text(x) for x in obj.get("flavour", []) if clean_text(x)],
            "fragrance": [clean_text(x) for x in obj.get("fragrance", []) if clean_text(x)],
            "other": [clean_text(x) for x in obj.get("other", []) if clean_text(x)]
        }
        # If all 4 arrays are completely empty, check if it should be empty cell
        if not any(res.values()):
            return None
        return json.dumps(res, ensure_ascii=False)
    except Exception:
        return None

def normalize_product_specifications(val: Any) -> Any:
    if val is None or pd.isna(val) or val == "":
        return None
    try:
        obj = json.loads(str(val)) if isinstance(val, str) else val
        if not isinstance(obj, dict):
            return None
            
        pack_size_raw = obj.get("pack_size") or {}
        if not isinstance(pack_size_raw, dict):
            pack_size_raw = {}
        pack_size = {
            "value": clean_text(pack_size_raw.get("value", "")),
            "unit": clean_text(pack_size_raw.get("unit", ""))
        }

        app_area = [clean_text(x) for x in obj.get("application_area", []) if clean_text(x)]
        pkg_type = clean_text(obj.get("packaging_type", ""))
        pkg_mat = [clean_text(x) for x in obj.get("packaging_material", []) if clean_text(x)]
        
        other_raw = obj.get("other", [])
        other = []
        if isinstance(other_raw, list):
            for item in other_raw:
                if isinstance(item, dict):
                    attr = clean_text(item.get("attribute", ""))
                    val_str = clean_text(item.get("value", ""))
                    if attr or val_str:
                        other.append({"attribute": attr, "value": val_str})

        res = {
            "pack_size": pack_size,
            "application_area": app_area,
            "packaging_type": pkg_type,
            "packaging_material": pkg_mat,
            "other": other
        }
        return json.dumps(res, ensure_ascii=False)
    except Exception:
        return None

def normalize_dimensions(val: Any) -> Any:
    if val is None or pd.isna(val) or val == "":
        return None
    try:
        obj = json.loads(str(val)) if isinstance(val, str) else val
        if not isinstance(obj, dict):
            return None
        res = {
            "height": clean_text(obj.get("height", "")),
            "width": clean_text(obj.get("width", "")),
            "depth": clean_text(obj.get("depth", "")),
            "unit": clean_text(obj.get("unit", ""))
        }
        # If all 3 dimensions are empty, return None
        if not res["height"] and not res["width"] and not res["depth"]:
            return None
        return json.dumps(res, ensure_ascii=False)
    except Exception:
        return None

def normalize_weight(val: Any) -> Any:
    if val is None or pd.isna(val) or val == "":
        return None
    try:
        obj = json.loads(str(val)) if isinstance(val, str) else val
        if not isinstance(obj, dict):
            return None
        res = {
            "value": clean_text(obj.get("value", "")),
            "unit": clean_text(obj.get("unit", ""))
        }
        if not res["value"]:
            return None
        return json.dumps(res, ensure_ascii=False)
    except Exception:
        return None

def normalize_nutrition(val: Any) -> Any:
    if val is None or pd.isna(val) or val == "":
        return None
    try:
        obj = json.loads(str(val)) if isinstance(val, str) else val
        if not isinstance(obj, dict):
            return None
            
        ss_raw = obj.get("serving_size") or {}
        if not isinstance(ss_raw, dict): ss_raw = {}
        serving_size = {
            "value": clean_text(ss_raw.get("value", "")),
            "unit": clean_text(ss_raw.get("unit", ""))
        }
        
        per_100g = {}
        for k, v in obj.get("per_100g", {}).items():
            try:
                per_100g[clean_text(k)] = float(v)
            except Exception:
                pass

        per_serving = {}
        for k, v in obj.get("per_serving", {}).items():
            try:
                per_serving[clean_text(k)] = float(v)
            except Exception:
                pass

        if not per_100g and not per_serving and not serving_size["value"]:
            return None

        res = {
            "serving_size": serving_size,
            "per_100g": per_100g,
            "per_serving": per_serving
        }
        return json.dumps(res, ensure_ascii=False)
    except Exception:
        return None

def normalize_string_list(val: Any) -> Any:
    if val is None or pd.isna(val) or val == "":
        return None
    try:
        obj = json.loads(str(val)) if isinstance(val, str) else val
        if not isinstance(obj, list):
            return None
        res = [clean_text(x) for x in obj if clean_text(x)]
        if not res:
            return None
        return json.dumps(res, ensure_ascii=False)
    except Exception:
        return None

def validate_submission_df(df: pd.DataFrame, expected_ids: List[int] = None, test_df: pd.DataFrame = None) -> Tuple[bool, List[str]]:
    errors = []
    
    if list(df.columns) != REQUIRED_COLUMNS:
        errors.append(f"Columns mismatch! Expected: {REQUIRED_COLUMNS}, Got: {list(df.columns)}")
    
    if expected_ids is not None:
        if len(df) != len(expected_ids):
            errors.append(f"Row count mismatch! Expected {len(expected_ids)}, got {len(df)}")
        if list(df["article_id"].astype(int)) != [int(x) for x in expected_ids]:
            errors.append("article_id values do not match expected IDs in order!")

    # Check for no null values inside JSON objects
    for idx, row in df.iterrows():
        for col in ["dimensions", "weight", "product_specifications", "variant_attributes", "nutritional_information"]:
            v = row[col]
            if pd.notna(v) and v:
                try:
                    parsed = json.loads(str(v))
                    # check for nulls in dict values
                    def check_no_none(d, path):
                        if isinstance(d, dict):
                            for k, val in d.items():
                                if val is None:
                                    errors.append(f"Row {idx} (ID {row['article_id']}): {col}.{path}.{k} is None/null")
                                else:
                                    check_no_none(val, f"{path}.{k}")
                        elif isinstance(d, list):
                            for i, val in enumerate(d):
                                if val is None:
                                    errors.append(f"Row {idx} (ID {row['article_id']}): {col}.{path}[{i}] is None/null")
                                else:
                                    check_no_none(val, f"{path}[{i}]")
                    check_no_none(parsed, col)
                except Exception as e:
                    errors.append(f"Row {idx}: Invalid JSON in {col}: {e}")

    return len(errors) == 0, errors
