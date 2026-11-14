import json
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple

def parse_cell(val: Any) -> Any:
    if pd.isna(val) or val is None or val == "":
        return None
    if isinstance(val, (dict, list)):
        return val
    try:
        return json.loads(str(val))
    except Exception:
        return str(val)

def evaluate_list_field(pred_list: List[str], ref_list: List[str]) -> Tuple[int, int, int]:
    """Computes TP, FP, FN for a list of string elements (case-insensitive)."""
    if pred_list is None: pred_list = []
    if ref_list is None: ref_list = []
    
    pred_set = set(str(x).lower().strip() for x in pred_list if str(x).strip())
    ref_set = set(str(x).lower().strip() for x in ref_list if str(x).strip())
    
    tp = len(pred_set.intersection(ref_set))
    fp = len(pred_set - ref_set)
    fn = len(ref_set - pred_set)
    return tp, fp, fn

def evaluate_key_values(pred_dict: Dict[str, Any], ref_dict: Dict[str, Any]) -> Tuple[int, int, int]:
    """Computes TP, FP, FN for key-value dictionary matches."""
    if pred_dict is None: pred_dict = {}
    if ref_dict is None: ref_dict = {}
    
    pred_items = {k.lower().strip(): str(v).lower().strip() for k, v in pred_dict.items() if v is not None and str(v).strip()}
    ref_items = {k.lower().strip(): str(v).lower().strip() for k, v in ref_dict.items() if v is not None and str(v).strip()}
    
    all_keys = set(pred_items.keys()).union(ref_items.keys())
    tp, fp, fn = 0, 0, 0
    for k in all_keys:
        in_p = k in pred_items
        in_r = k in ref_items
        if in_p and in_r:
            if pred_items[k] == ref_items[k]:
                tp += 1
            else:
                fp += 1
                fn += 1
        elif in_p and not in_r:
            fp += 1
        elif not in_p and in_r:
            fn += 1
    return tp, fp, fn

def calculate_f1(tp: int, fp: int, fn: int) -> float:
    denom = 2 * tp + fp + fn
    if denom == 0:
        return 1.0  # Perfect agreement when both reference and prediction are empty
    return (2.0 * tp) / denom

def evaluate_submission(pred_df: pd.DataFrame, ref_df: pd.DataFrame) -> Dict[str, float]:
    """
    Evaluates pred_df against ref_df across all 10 target fields according to Zindi metric.
    Returns individual field scores and overall mean score.
    """
    scores = {}
    
    # 1. Text fields (Token-level F1 / overlap)
    text_fields = ["online_name", "short_description", "long_description"]
    for field in text_fields:
        f1_list = []
        for i in range(len(ref_df)):
            ref_val = ref_df.iloc[i][field]
            pred_val = pred_df.iloc[i][field]
            if pd.isna(ref_val) or str(ref_val).strip() == "":
                continue
            ref_tokens = str(ref_val).lower().split()
            pred_tokens = str(pred_val).lower().split() if pd.notna(pred_val) else []
            tp, fp, fn = evaluate_list_field(pred_tokens, ref_tokens)
            f1_list.append(calculate_f1(tp, fp, fn))
        scores[field] = float(np.mean(f1_list)) if len(f1_list) > 0 else 1.0

    # 2. Structured fields
    struct_fields = [
        "ingredient_information",
        "storage_instructions",
        "variant_attributes",
        "product_specifications",
        "weight",
        "dimensions",
        "nutritional_information"
    ]
    
    for field in struct_fields:
        total_tp, total_fp, total_fn = 0, 0, 0
        has_evaluable = False
        for i in range(len(ref_df)):
            ref_val = parse_cell(ref_df.iloc[i][field])
            pred_val = parse_cell(pred_df.iloc[i][field])
            
            if ref_val is None and pred_val is None:
                continue
            
            has_evaluable = True
            if field in ["ingredient_information", "storage_instructions"]:
                tp, fp, fn = evaluate_list_field(pred_val, ref_val)
            elif field in ["variant_attributes"]:
                tp, fp, fn = 0, 0, 0
                keys = ["shade", "flavour", "fragrance", "other"]
                p_dict = pred_val if isinstance(pred_val, dict) else {}
                r_dict = ref_val if isinstance(ref_val, dict) else {}
                for k in keys:
                    t, f_p, f_n = evaluate_list_field(p_dict.get(k, []), r_dict.get(k, []))
                    tp += t; fp += f_p; fn += f_n
            elif field in ["weight", "dimensions"]:
                p_dict = pred_val if isinstance(pred_val, dict) else {}
                r_dict = ref_val if isinstance(ref_val, dict) else {}
                tp, fp, fn = evaluate_key_values(p_dict, r_dict)
            elif field in ["nutritional_information"]:
                tp, fp, fn = 0, 0, 0
                p_dict = pred_val if isinstance(pred_val, dict) else {}
                r_dict = ref_val if isinstance(ref_val, dict) else {}
                t1, fp1, fn1 = evaluate_key_values(p_dict.get("serving_size", {}), r_dict.get("serving_size", {}))
                t2, fp2, fn2 = evaluate_key_values(p_dict.get("per_100g", {}), r_dict.get("per_100g", {}))
                t3, fp3, fn3 = evaluate_key_values(p_dict.get("per_serving", {}), r_dict.get("per_serving", {}))
                tp = t1 + t2 + t3
                fp = fp1 + fp2 + fp3
                fn = fn1 + fn2 + fn3
            elif field in ["product_specifications"]:
                tp, fp, fn = 0, 0, 0
                p_dict = pred_val if isinstance(pred_val, dict) else {}
                r_dict = ref_val if isinstance(ref_val, dict) else {}
                t1, fp1, fn1 = evaluate_key_values(p_dict.get("pack_size", {}), r_dict.get("pack_size", {}))
                t2, fp2, fn2 = evaluate_list_field(p_dict.get("application_area", []), r_dict.get("application_area", []))
                t3, fp3, fn3 = (1, 0, 0) if str(p_dict.get("packaging_type", "")).lower() == str(r_dict.get("packaging_type", "")).lower() and r_dict.get("packaging_type") else (0, 1 if p_dict.get("packaging_type") else 0, 1 if r_dict.get("packaging_type") else 0)
                t4, fp4, fn4 = evaluate_list_field(p_dict.get("packaging_material", []), r_dict.get("packaging_material", []))
                tp = t1 + t2 + t3 + t4
                fp = fp1 + fp2 + fp3 + fp4
                fn = fn1 + fn2 + fn3 + fn4
                
            total_tp += tp
            total_fp += fp
            total_fn += fn
            
        if has_evaluable:
            scores[field] = calculate_f1(total_tp, total_fp, total_fn)
        else:
            scores[field] = 1.0

    scores["overall_mean_f1"] = float(np.mean(list(scores.values())))
    return scores

if __name__ == "__main__":
    # Test perfect match on template.csv against itself
    ref = pd.read_csv("template.csv")
    res = evaluate_submission(ref, ref)
    print("Self-evaluation results on template.csv:")
    for k, v in res.items():
        print(f"  {k}: {v:.4f}")
