import sys
sys.path.append('.')
import pandas as pd
from src.validator import REQUIRED_COLUMNS, validate_submission_df

sample_df = pd.read_csv("SampleSubmission.csv")
sample_ids = sample_df["article_id"].astype(int).tolist()

for v, p in [
    ("V4", "submissions/submission_v4_masterpiece_crlf_bom.csv"),
    ("V5", "submissions/submission_v5_cross_catalog_crlf_bom.csv")
]:
    print(f"\n==================== {v} FINAL AUDIT ====================")
    with open(p, "rb") as f:
        data = f.read()
    print(f"Path: {p}")
    print(f"Bytes: {len(data)}")
    print(f"UTF-8 BOM present: {data.startswith(b'\xef\xbb\xbf')}")
    print(f"CRLF line count: {data.count(b'\r\n')}")
    
    df = pd.read_csv(p)
    print(f"Rows: {len(df)}, Columns: {len(df.columns)}")
    print(f"Nulls: {df.isna().sum().sum()}")
    is_valid, errs = validate_submission_df(df, expected_ids=sample_ids)
    print(f"Validation: {'PASSED' if is_valid else 'FAILED'} (errors: {errs})")
