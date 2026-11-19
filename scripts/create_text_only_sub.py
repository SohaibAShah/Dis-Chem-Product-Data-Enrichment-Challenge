import pandas as pd
from src.validator import REQUIRED_COLUMNS

def create_text_only_submission():
    sample_path = "SampleSubmission.csv"
    pred_path = "submissions/submission_bulletproof.csv"
    
    sample_df = pd.read_csv(sample_path)
    pred_df = pd.read_csv(pred_path)
    
    print(f"Sample rows: {len(sample_df)}, Pred rows: {len(pred_df)}")
    
    # We take article_id, online_name, short_description, long_description from pred_df
    # and ensure exact row ordering matching SampleSubmission.csv
    sample_ids = sample_df["article_id"].astype(int).tolist()
    
    pred_df["article_id"] = pred_df["article_id"].astype(int)
    out_df = pred_df.set_index("article_id").reindex(sample_ids).reset_index()
    
    # Blank out all 7 structured columns
    structured_cols = [
        'ingredient_information', 'storage_instructions', 'variant_attributes',
        'product_specifications', 'weight', 'dimensions', 'nutritional_information'
    ]
    for col in structured_cols:
        out_df[col] = None
        
    out_df = out_df[REQUIRED_COLUMNS]
    
    # 1. Standard UTF-8 (Linux LF)
    out_path_standard = "submissions/submission_text_only.csv"
    out_df.to_csv(out_path_standard, index=False, lineterminator="\n", encoding="utf-8")
    
    # 2. Windows CRLF + UTF-8 with BOM (identical byte pattern to SampleSubmission.csv)
    out_path_crlf_bom = "submissions/submission_text_only_crlf_bom.csv"
    out_df.to_csv(out_path_crlf_bom, index=False, lineterminator="\r\n", encoding="utf-8-sig")
    
    print(f"Saved: {out_path_standard}")
    print(f"Saved: {out_path_crlf_bom}")
    
    print("\nNon-null count in text-only submission:")
    print(out_df.notna().sum())
    
    # Verify line counts
    with open(out_path_standard, "r", encoding="utf-8") as f:
        lines_std = f.readlines()
    print(f"Standard physical lines: {len(lines_std)}")
    assert len(lines_std) == 1158

if __name__ == "__main__":
    create_text_only_submission()
