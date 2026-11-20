import csv

path_v2 = "submissions/submission_v2_text_enhanced_crlf_bom.csv"
path_good = "submissions/submission_rank_jumper_crlf_bom.csv"

# Check standard csv reader
with open(path_v2, "r", encoding="utf-8-sig") as f:
    reader = csv.reader(f)
    rows_v2 = list(reader)

with open(path_good, "r", encoding="utf-8-sig") as f:
    reader = csv.reader(f)
    rows_good = list(reader)

print(f"Total CSV rows in v2: {len(rows_v2)}")
print(f"Total CSV rows in good: {len(rows_good)}")

assert len(rows_v2) == 1158
assert len(rows_good) == 1158

# Check column count of every single row
col_errors = 0
for i, r in enumerate(rows_v2):
    if len(r) != 11:
        print(f"Row {i} has {len(r)} columns instead of 11!")
        col_errors += 1
print(f"Column count errors: {col_errors}")

# Now let's see which rows changed between good and v2
diff_rows = []
for i in range(1, 1158):
    if rows_v2[i] != rows_good[i]:
        aid = rows_v2[i][0]
        # Find which columns changed
        col_diffs = []
        for c in range(11):
            if rows_v2[i][c] != rows_good[i][c]:
                col_diffs.append((rows_good[0][c], rows_good[i][c], rows_v2[i][c]))
        diff_rows.append((aid, col_diffs))

print(f"\nTotal rows with differences: {len(diff_rows)}")
