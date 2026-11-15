import pandas as pd
import json

print("=== 1. Checking raw bytes and line endings ===")
for filename in ["SampleSubmission.csv", "template.csv", "submissions/baseline_submission.csv"]:
    with open(filename, "rb") as f:
        head_bytes = f.read(500)
        has_crlf = b"\r\n" in head_bytes
        has_bom = head_bytes.startswith(b"\xef\xbb\xbf")
        print(f"{filename}:")
        print(f"  Starts with BOM: {has_bom}")
        print(f"  Has CRLF: {has_crlf}")

print("\n=== 2. Checking first 2 raw lines ===")
for filename in ["SampleSubmission.csv", "template.csv", "submissions/baseline_submission.csv"]:
    with open(filename, "r", encoding="utf-8", errors="ignore") as f:
        print(f"{filename} line 1: {repr(f.readline()[:100])}")
        print(f"{filename} line 2: {repr(f.readline()[:100])}")

print("\n=== 3. Checking multiline / newline inside cells in baseline_submission.csv ===")
df = pd.read_csv("submissions/baseline_submission.csv")
multiline_cells = {}
for col in df.columns:
    count = 0
    for val in df[col].dropna():
        if "\n" in str(val) or "\r" in str(val):
            count += 1
    if count > 0:
        multiline_cells[col] = count
print(f"Columns with newlines inside cells: {multiline_cells}")

print("\n=== 4. Checking template.csv for newlines inside cells ===")
tmpl = pd.read_csv("template.csv")
tmpl_multiline = {}
for col in tmpl.columns:
    count = 0
    for val in tmpl[col].dropna():
        if "\n" in str(val) or "\r" in str(val):
            count += 1
    if count > 0:
        tmpl_multiline[col] = count
print(f"template.csv columns with newlines inside cells: {tmpl_multiline}")
