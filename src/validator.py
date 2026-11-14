import json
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

def serialize_cell(val: Any) -> Any:
    """Serializes a Python object into a submission CSV cell."""
    if val is None:
        return None
    if isinstance(val, list):
        if len(val) == 0:
            return None
        return json.dumps(val, ensure_ascii=False)
    if isinstance(val, dict):
        if len(val) == 0:
            return None
        return json.dumps(val, ensure_ascii=False)
    if isinstance(val, float) and pd.isna(val):
        return None
    s = str(val).strip()
    if s == "" or s.lower() == "nan" or s.lower() == "none" or s.lower() == "null":
        return None
    return s

def validate_submission_df(df: pd.DataFrame, expected_ids: List[int] = None, test_df: pd.DataFrame = None) -> Tuple[bool, List[str]]:
    """
    Validates a submission DataFrame against all competition rules:
    - Required columns
    - Row count and ID alignment
    - Format adherence for JSON cells
    - Strict blank cells for do_not_predict_fields
    """
    errors = []
    
    # 1. Column check
    if list(df.columns) != REQUIRED_COLUMNS:
        errors.append(f"Columns mismatch! Expected: {REQUIRED_COLUMNS}, Got: {list(df.columns)}")
    
    # 2. Row count and IDs check
    if expected_ids is not None:
        if len(df) != len(expected_ids):
            errors.append(f"Row count mismatch! Expected {len(expected_ids)}, got {len(df)}")
        if list(df["article_id"].astype(int)) != [int(x) for x in expected_ids]:
            errors.append("article_id values do not match expected IDs in order!")

    # 3. do_not_predict_fields check
    if test_df is not None and "do_not_predict_fields" in test_df.columns:
        for idx, row in test_df.iterrows():
            dnp_raw = row["do_not_predict_fields"]
            if pd.notna(dnp_raw):
                dnp_list = json.loads(dnp_raw)
                for field in dnp_list:
                    if field in df.columns:
                        sub_val = df.iloc[idx][field]
                        if pd.notna(sub_val) and str(sub_val).strip() != "":
                            errors.append(f"Row {idx} (ID {row['record_id']}): Field '{field}' is in do_not_predict_fields but has value: {sub_val}")

    # 4. JSON parse check for non-empty structured cells
    json_fields = [
        "ingredient_information",
        "storage_instructions",
        "variant_attributes",
        "product_specifications",
        "weight",
        "dimensions",
        "nutritional_information"
    ]
    
    for idx, row in df.iterrows():
        for f in json_fields:
            val = row[f]
            if pd.notna(val) and str(val).strip() != "":
                try:
                    parsed = json.loads(str(val))
                    if f in ["ingredient_information", "storage_instructions"]:
                        if not isinstance(parsed, list):
                            errors.append(f"Row {idx}: {f} must be a JSON array, got {type(parsed).__name__}")
                    elif f in ["variant_attributes", "product_specifications", "weight", "dimensions", "nutritional_information"]:
                        if not isinstance(parsed, dict):
                            errors.append(f"Row {idx}: {f} must be a JSON object, got {type(parsed).__name__}")
                except Exception as e:
                    errors.append(f"Row {idx}: Failed to parse JSON in {f}: {e}")

    return len(errors) == 0, errors

if __name__ == "__main__":
    # Test validator against template.csv
    template_df = pd.read_csv("template.csv")
    template_input = pd.read_csv("template_input.csv")
    is_valid, errs = validate_submission_df(
        template_df, 
        expected_ids=template_input["record_id"].tolist(),
        test_df=template_input
    )
    print(f"Template.csv validation: {'PASSED' if is_valid else 'FAILED'}")
    if not is_valid:
        for e in errs[:10]:
            print("  ", e)
