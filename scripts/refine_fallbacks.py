import os
import json
import pandas as pd
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
from rich.console import Console

from src.pipeline import EnrichmentPipeline
from src.validator import validate_submission_df, REQUIRED_COLUMNS

console = Console()

def refine_fallbacks():
    sub_path = "submissions/baseline_submission.csv"
    test_path = "Test_Masked.csv"
    
    df = pd.read_csv(sub_path)
    test_df = pd.read_csv(test_path)
    
    # Identify records where product_specifications is missing but not in DNP
    fallback_indices = []
    for i in range(len(df)):
        row = df.iloc[i]
        test_row = test_df.iloc[i]
        dnp = json.loads(test_row["do_not_predict_fields"]) if pd.notna(test_row["do_not_predict_fields"]) else []
        if "product_specifications" not in dnp and pd.isna(row["product_specifications"]):
            fallback_indices.append(i)

    console.print(f"[bold cyan]Found {len(fallback_indices)} fallback records to refine with LLM...[/bold cyan]")
    if not fallback_indices:
        console.print("[green]No fallbacks found! All records are enriched.[/green]")
        return

    pipeline = EnrichmentPipeline()
    lock = threading.Lock()
    pbar = tqdm(total=len(fallback_indices), desc="Refining fallbacks")

    def process_idx(idx):
        test_row_dict = test_df.iloc[idx].to_dict()
        enriched_row = pipeline.enrich_record(test_row_dict)
        with lock:
            for col in REQUIRED_COLUMNS:
                df.at[idx, col] = enriched_row[col]
            pbar.update(1)

    # Use 2 workers to avoid 429 rate limit errors
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [executor.submit(process_idx, idx) for idx in fallback_indices]
        for f in as_completed(futures):
            try:
                f.result()
            except Exception as e:
                console.print(f"[red]Error during refinement: {e}[/red]")

    pbar.close()

    # Re-save final submission
    df = df[REQUIRED_COLUMNS]
    df.to_csv(sub_path, index=False, lineterminator="\n")
    console.print(f"[bold green]Updated and saved refined submission to {sub_path}![/bold green]")

    # Validate
    is_valid, errs = validate_submission_df(
        df,
        expected_ids=test_df["record_id"].tolist(),
        test_df=test_df
    )
    if is_valid:
        console.print("[bold green]✓ Refined submission validation PASSED (100% compliant)![/bold green]")
    else:
        console.print("[bold red]✗ Validation failed:[/bold red]")
        for e in errs[:10]:
            console.print(f"  - {e}")

if __name__ == "__main__":
    refine_fallbacks()
