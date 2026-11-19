import csv

print("=== SampleSubmission.csv line 0 & 1 ===")
with open("SampleSubmission.csv", "r", encoding="utf-8") as f:
    for i in range(3):
        print(repr(f.readline()))

print("\n=== template.csv line 0 & 1 ===")
with open("template.csv", "r", encoding="utf-8") as f:
    for i in range(3):
        print(repr(f.readline()[:120]))

print("\n=== submission_bulletproof.csv line 0 & 1 ===")
with open("submissions/submission_bulletproof.csv", "r", encoding="utf-8") as f:
    for i in range(3):
        print(repr(f.readline()[:120]))
