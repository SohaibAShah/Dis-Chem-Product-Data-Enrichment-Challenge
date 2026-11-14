import os
import pandas as pd
from tqdm import tqdm
from rich.console import Console
from rich.table import Table

from src.pipeline import EnrichmentPipeline
from src.validator import validate_submission_df
from src.evaluator import evaluate_submission

console = Console()

def run_template_evaluation():
    console.print("[bold green]Starting evaluation on template_input.csv (14 examples)...[/bold green]")
    
    inp_df = pd.read_csv("template_input.csv")
    ref_df = pd.read_csv("template.csv")
    
    pipeline = EnrichmentPipeline()
    results = []
    
    for idx in tqdm(range(len(inp_df)), desc="Enriching template records"):
        row = inp_df.iloc[idx].to_dict()
        pred_row = pipeline.enrich_record(row)
        results.append(pred_row)
        
    pred_df = pd.DataFrame(results)
    os.makedirs("submissions", exist_ok=True)
    pred_df.to_csv("submissions/template_pred.csv", index=False)
    console.print("[green]Saved predictions to submissions/template_pred.csv[/green]")
    
    # 1. Validation
    is_valid, errs = validate_submission_df(
        pred_df, 
        expected_ids=inp_df["record_id"].tolist(),
        test_df=inp_df
    )
    if is_valid:
        console.print("[bold green]✓ Submission DataFrame validation PASSED (100% compliant)![/bold green]")
    else:
        console.print("[bold red]✗ Submission validation FAILED with errors:[/bold red]")
        for e in errs[:10]:
            console.print(f"  [red]- {e}[/red]")
            
    # 2. Evaluation metrics
    metrics = evaluate_submission(pred_df, ref_df)
    
    table = Table(title="Evaluation Metrics on 14 Ground Truth Templates")
    table.add_column("Field / Metric", justify="left", style="cyan", no_wrap=True)
    table.add_column("F1 Score", justify="right", style="magenta")
    
    for k, v in metrics.items():
        if k == "overall_mean_f1":
            table.add_section()
            table.add_row(f"[bold]{k}[/bold]", f"[bold]{v:.4f}[/bold]")
        else:
            table.add_row(k, f"{v:.4f}")
            
    console.print(table)
    return metrics

if __name__ == "__main__":
    run_template_evaluation()
