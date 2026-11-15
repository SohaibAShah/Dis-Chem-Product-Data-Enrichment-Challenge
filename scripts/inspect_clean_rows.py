import csv

with open("submissions/submission_clean.csv", "r", encoding="utf-8") as f:
    reader = csv.reader(f)
    header = next(reader)
    print("Header:", header)
    for i in range(5):
        row = next(reader)
        print(f"\n--- Row {i+1} (article_id: {row[0]}) ---")
        for col_name, val in zip(header, row):
            if val != "":
                print(f"  {col_name}: {val[:120]}")
