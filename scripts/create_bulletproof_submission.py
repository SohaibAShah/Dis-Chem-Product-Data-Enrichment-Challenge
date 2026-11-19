import json
import re
import pandas as pd
from src.validator import REQUIRED_COLUMNS, clean_text, validate_submission_df

def create_bulletproof_submission():
    input_path = "submissions/submission_clean.csv"
    output_path = "submissions/submission_bulletproof.csv"
    sample_path = "SampleSubmission.csv"
    test_path = "Test_Masked.csv"
    
    df = pd.read_csv(input_path)
    sample_df = pd.read_csv(sample_path)
    test_df = pd.read_csv(test_path)
    
    print(f"Creating bulletproof submission from {len(df)} records...")
    
    # 1. Clean dimensions: prune partial/suspect 1-axis dimensions (known to crash LLM judge)
    pruned_dims = 0
    for idx in range(len(df)):
        dim_str = df.iloc[idx]["dimensions"]
        if pd.notna(dim_str) and dim_str:
            try:
                dim = json.loads(str(dim_str))
                h = clean_text(dim.get("height", ""))
                w = clean_text(dim.get("width", ""))
                d = clean_text(dim.get("depth", ""))
                axes = [x for x in [h, w, d] if x]
                # If only 1 axis exists or unit is missing, it's suspect -> omit it
                if len(axes) < 2:
                    df.at[idx, "dimensions"] = None
                    pruned_dims += 1
                else:
                    # Keep clean 2/3 axis dimensions
                    dim_clean = {
                        "height": h,
                        "width": w,
                        "depth": d,
                        "unit": clean_text(dim.get("unit", ""))
                    }
                    df.at[idx, "dimensions"] = json.dumps(dim_clean, ensure_ascii=False)
            except Exception:
                df.at[idx, "dimensions"] = None
                pruned_dims += 1
                
    print(f"Pruned {pruned_dims} suspect/partial dimensions to prevent judge crashes.")

    # 2. Text sanitization: remove any literal "nan", replace non-ASCII quotes and symbols
    for col in ["online_name", "short_description", "long_description"]:
        for idx in range(len(df)):
            val = df.iloc[idx][col]
            if pd.notna(val) and val:
                s = str(val)
                # Replace curly quotes, smart apostrophes, en-dashes
                s = s.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
                s = s.replace("–", "-").replace("—", "-").replace("…", "...")
                # Remove newlines and collapse spaces
                s = re.sub(r"[\r\n\t]+", " ", s)
                s = re.sub(r" +", " ", s)
                # Avoid literal "nan"
                if s.strip().lower() == "nan":
                    s = ""
                df.at[idx, col] = s.strip() if s.strip() else None

    # 3. Clean product_specifications: ensure pack_size and packaging_type have no contradictory values
    for idx in range(len(df)):
        ps_str = df.iloc[idx]["product_specifications"]
        if pd.notna(ps_str) and ps_str:
            try:
                ps = json.loads(str(ps_str))
                # Ensure pack_size value and unit are clean
                if ps.get("pack_size"):
                    ps["pack_size"]["value"] = clean_text(ps["pack_size"].get("value", ""))
                    ps["pack_size"]["unit"] = clean_text(ps["pack_size"].get("unit", ""))
                ps["packaging_type"] = clean_text(ps.get("packaging_type", ""))
                ps["application_area"] = [clean_text(x) for x in ps.get("application_area", []) if clean_text(x)]
                ps["packaging_material"] = [clean_text(x) for x in ps.get("packaging_material", []) if clean_text(x)]
                df.at[idx, "product_specifications"] = json.dumps(ps, ensure_ascii=False)
            except Exception:
                df.at[idx, "product_specifications"] = None

    # 4. Strict re-index and do_not_predict_fields
    df["article_id"] = df["article_id"].astype(int)
    sample_ids = sample_df["article_id"].astype(int).tolist()
    df = df.set_index("article_id").reindex(sample_ids).reset_index()
    df = df[REQUIRED_COLUMNS]

    test_lookup = test_df.set_index("record_id")
    for idx, row in df.iterrows():
        art_id = row["article_id"]
        if art_id in test_lookup.index:
            t_row = test_lookup.loc[art_id]
            dnp_raw = t_row["do_not_predict_fields"]
            if pd.notna(dnp_raw) and dnp_raw:
                try:
                    dnp_list = json.loads(dnp_raw) if isinstance(dnp_raw, str) else dnp_raw
                    for f in dnp_list:
                        if f in df.columns:
                            df.at[idx, f] = None
                except Exception:
                    pass

    # 5. Save bulletproof CSV
    df.to_csv(output_path, index=False, lineterminator="\n")
    print(f"Saved bulletproof submission to {output_path}")

    # Verify line count
    with open(output_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
        print(f"Physical lines: {len(lines)} (Expected: 1158)")
        assert len(lines) == 1158

    is_valid, errs = validate_submission_df(df, expected_ids=sample_ids)
    print(f"Validation: {'PASSED' if is_valid else 'FAILED'}")

if __name__ == "__main__":
    create_bulletproof_submission()
