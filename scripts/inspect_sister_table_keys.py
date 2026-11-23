import pandas as pd
import json
import re
from collections import Counter

unlab_df = pd.read_csv("unlabelled_data.csv")
test_df = pd.read_csv("Test_Masked.csv")

def get_base_id(rid):
    s = str(rid).strip()
    return s[:6] if len(s) == 9 else s

test_df['base_id'] = test_df['record_id'].apply(get_base_id)
unlab_df['base_id'] = unlab_df['record_id'].apply(get_base_id)

test_bases = set(test_df['base_id'])
sister_tables = unlab_df[unlab_df['base_id'].isin(test_bases)]

key_counter = Counter()
sample_rows = []

for _, row in sister_tables.iterrows():
    raw_spec = row.get('Specifications')
    if pd.notna(raw_spec) and '<table>' in str(raw_spec):
        pairs = re.findall(r'<tr>\s*<td>(.*?)<\/td>\s*<td>(.*?)<\/td>\s*<\/tr>', str(raw_spec), re.I)
        for k, v in pairs:
            key_counter[k.strip().lower()] += 1
            if len(sample_rows) < 10:
                sample_rows.append((row['Product Name'], k.strip(), v.strip()))

print("Specification table keys in unlabelled parent sisters:")
for k, cnt in key_counter.most_common(20):
    print(f"  {k}: {cnt}")

print("\nSample key-value pairs:")
for name, k, v in sample_rows[:8]:
    print(f"  [{name}] {k} -> {v}")
