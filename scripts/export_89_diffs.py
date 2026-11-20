import csv

path_v2 = "submissions/submission_v2_text_enhanced_crlf_bom.csv"
path_good = "submissions/submission_rank_jumper_crlf_bom.csv"

with open(path_v2, "r", encoding="utf-8-sig") as f:
    rows_v2 = list(csv.reader(f))

with open(path_good, "r", encoding="utf-8-sig") as f:
    rows_good = list(csv.reader(f))

headers = rows_good[0]

with open("scripts/diff_89_rows.txt", "w", encoding="utf-8") as out:
    for i in range(1, 1158):
        if rows_v2[i] != rows_good[i]:
            aid = rows_v2[i][0]
            out.write(f"=== Row {i} | Article ID {aid} ===\n")
            for c in range(11):
                if rows_v2[i][c] != rows_good[i][c]:
                    out.write(f"  Field: {headers[c]}\n")
                    out.write(f"    OLD: {repr(rows_good[i][c])}\n")
                    out.write(f"    NEW: {repr(rows_v2[i][c])}\n")
            out.write("\n")

print("Written all 89 row diffs to scripts/diff_89_rows.txt")
