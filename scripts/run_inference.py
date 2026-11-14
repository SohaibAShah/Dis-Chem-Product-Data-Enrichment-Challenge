import os
import argparse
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
    batch_save_interval: int = 25,
    limit: int = None
):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    console.print(f"[bold green]Loading test data from {test_path}...[/bold green]")
    test_df = pd.read_csv(test_path)
    
    if limit:
        test_df = test_df.head(limit)
        console.print(f"[yellow]Limiting inference to first {limit} records.[/yellow]")

    total_records = len(test_df)
    console.print(f"Total records to enrich: [bold]{total_records}[/bold]")

    # Check for existing checkpoint to resume
    results = []
    processed_ids = set()
    if os.path.exists(checkpoint_path):
        chk_df = pd.read_csv(checkpoint_path)
        if len(chk_df) > 0 and "article_id" in chk_df.columns:
            results = chk_df.to_dict(orient="records")
            processed_ids = set(chk_df["article_id"].astype(int))
            console.print(f"[cyan]Resuming from checkpoint! Already processed {len(processed_ids)} records.[/cyan]")

    pipeline = EnrichmentPipeline()

    for idx in tqdm(range(total_records), desc="Processing test records"):
        row = test_df.iloc[idx].to_dict()
        rec_id = int(row.get("record_id", row.get("article_id", 0)))
        
        if rec_id in processed_ids:
            continue
            
        pred_row = pipeline.enrich_record(row)
        results.append(pred_row)
        processed_ids.add(rec_id)

        # Batch save checkpoint
        if len(results) % batch_save_interval == 0:
            pd.DataFrame(results).to_csv(checkpoint_path, index=False)

    # Save final results in exact test_df order
    res_df = pd.DataFrame(results)
    # Reorder according to test_df record_ids
    res_df["article_id"] = res_df["article_id"].astype(int)
    test_ids = test_df["record_id"].astype(int).tolist()
    res_df = res_df.set_index("article_id").reindex(test_ids).reset_index()
    res_df = res_df[REQUIRED_COLUMNS]

    # Save final submission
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
    parser.add_argument("--batch-size", type=int, default=25, help="Checkpoint batch size")
    args = parser.parse_args()

    run_inference(limit=args.limit, batch_save_interval=args.batch_size)
