import os
import argparse
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd
from tqdm import tqdm
from rich.console import Console

from src.pipeline import EnrichmentPipeline
from src.validator import validate_submission_df, REQUIRED_COLUMNS

console = Console()

def run_inference(
    test_path: str = "Test_Masked.csv",
    sample_sub_path: str = "SampleSubmission.csv",
    output_path: str = "submissions/baseline_submission.csv",
    checkpoint_path: str = "submissions/checkpoint_test_pred.csv",
    batch_save_interval: int = 20,
    limit: int = None,
    workers: int = 5
):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    console.print(f"[bold green]Loading test data from {test_path}...[/bold green]")
    test_df = pd.read_csv(test_path)
    
    if limit:
        test_df = test_df.head(limit)
        console.print(f"[yellow]Limiting inference to first {limit} records.[/yellow]")

    total_records = len(test_df)
    console.print(f"Total records to enrich: [bold]{total_records}[/bold] using [bold]{workers}[/bold] worker threads.")

    # Check for existing checkpoint to resume
    results = []
    processed_ids = set()
    if os.path.exists(checkpoint_path):
        chk_df = pd.read_csv(checkpoint_path)
        if len(chk_df) > 0 and "article_id" in chk_df.columns:
            results = chk_df.to_dict(orient="records")
            processed_ids = set(chk_df["article_id"].astype(int))
            console.print(f"[cyan]Resuming from checkpoint! Already processed {len(processed_ids)} records.[/cyan]")

    items_to_process = []
    for idx in range(total_records):
        row = test_df.iloc[idx].to_dict()
        rec_id = int(row.get("record_id", row.get("article_id", 0)))
        if rec_id not in processed_ids:
            items_to_process.append(row)

    console.print(f"Records remaining to process: [bold]{len(items_to_process)}[/bold]")

    pipeline = EnrichmentPipeline()
    lock = threading.Lock()
    pbar = tqdm(total=len(items_to_process), desc="Enriching test catalogue")

    def process_row(row_dict):
        res = pipeline.enrich_record(row_dict)
        with lock:
            results.append(res)
            processed_ids.add(int(res["article_id"]))
            pbar.update(1)
            if len(results) % batch_save_interval == 0:
                pd.DataFrame(results).to_csv(checkpoint_path, index=False)

    if workers > 1:
        with ThreadPoolExecutor(max_workers=workers) as executor:
            futures = [executor.submit(process_row, row) for row in items_to_process]
            for future in as_completed(futures):
                try:
                    future.result()
                except Exception as e:
                    console.print(f"[red]Worker error: {e}[/red]")
    else:
        for row in items_to_process:
            process_row(row)

    pbar.close()

    # Save final results in exact test_df order
    res_df = pd.DataFrame(results)
    res_df["article_id"] = res_df["article_id"].astype(int)
    test_ids = test_df["record_id"].astype(int).tolist()
    res_df = res_df.set_index("article_id").reindex(test_ids).reset_index()
    res_df = res_df[REQUIRED_COLUMNS]

    # Save final submission with Unix LF line terminator
    res_df.to_csv(output_path, index=False, lineterminator="\n")
    console.print(f"[bold green]Saved final submission to {output_path}![/bold green]")

    # Validate final submission
    sample_sub = pd.read_csv(sample_sub_path)
    is_valid, errs = validate_submission_df(
        res_df,
        expected_ids=test_df["record_id"].tolist(),
        test_df=test_df
    )

    if is_valid:
        console.print("[bold green]✓ Submission validation PASSED! Ready for Zindi upload.[/bold green]")
    else:
        console.print("[bold red]✗ Submission validation FAILED with errors:[/bold red]")
        for e in errs[:10]:
            console.print(f"  [red]- {e}[/red]")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Dis-Chem enrichment inference")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of test records to run")
    parser.add_argument("--workers", type=int, default=5, help="Number of concurrent worker threads")
    parser.add_argument("--batch-size", type=int, default=20, help="Checkpoint batch size")
    args = parser.parse_args()

    run_inference(limit=args.limit, workers=args.workers, batch_save_interval=args.batch_size)
