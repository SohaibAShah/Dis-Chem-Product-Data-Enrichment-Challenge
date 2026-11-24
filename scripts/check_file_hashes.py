import os
import hashlib
import glob
import pandas as pd

def get_hash(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()

print("=== Submissions in WSL ===")
for p in sorted(glob.glob("submissions/*.csv")):
    sz = os.path.getsize(p)
    h = get_hash(p)
    print(f"{os.path.basename(p):45} | Size: {sz:8} | MD5: {h}")

print("\n=== Submissions in Windows Downloads ===")
win_files = glob.glob("/mnt/c/Users/ASUS/Downloads/*dischem*.csv")
for p in sorted(win_files):
    sz = os.path.getsize(p)
    h = get_hash(p)
    print(f"{os.path.basename(p):45} | Size: {sz:8} | MD5: {h}")
