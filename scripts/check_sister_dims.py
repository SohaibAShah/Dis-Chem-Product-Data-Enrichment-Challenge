import pandas as pd
import re

unlab = pd.read_csv("unlabelled_data.csv")
test = pd.read_csv("Test_Masked.csv")

def get_base_id(rid):
    s = str(rid).strip()
    return s[:6] if len(s) == 9 else s

test['base_id'] = test['record_id'].apply(get_base_id)
unlab['base_id'] = unlab['record_id'].apply(get_base_id)

unlab_by_base = {}
for _, row in unlab.iterrows():
    b = row['base_id']
    if b not in unlab_by_base:
        unlab_by_base[b] = []
    unlab_by_base[b].append(row)

can_recover_dims = 0
can_recover_wt = 0

sample_recovered = []

for _, t_row in test.iterrows():
    b = t_row['base_id']
    if b in unlab_by_base:
        for s in unlab_by_base[b]:
            raw_s = str(s.get('Specifications', ''))
            if 'height' in raw_s.lower() and 'width' in raw_s.lower() and 'depth' in raw_s.lower():
                mh = re.search(r'<tr><td>Height</td><td>(.*?)</td></tr>', raw_s, re.I)
                mw = re.search(r'<tr><td>Width</td><td>(.*?)</td></tr>', raw_s, re.I)
                md = re.search(r'<tr><td>Depth</td><td>(.*?)</td></tr>', raw_s, re.I)
                mwt = re.search(r'<tr><td>Weight</td><td>(.*?)</td></tr>', raw_s, re.I)
                if mh and mw and md:
                    can_recover_dims += 1
                    if mwt: can_recover_wt += 1
                    if len(sample_recovered) < 5:
                        sample_recovered.append((t_row['Product Name'], s.get('Product Name'), mh.group(1), mw.group(1), md.group(1), mwt.group(1) if mwt else ''))
                    break

print(f"Test products whose exact sister in unlabelled has full dimensions: {can_recover_dims}")
print(f"Test products whose exact sister in unlabelled has weight: {can_recover_wt}")
print("\nSample recovered:")
for item in sample_recovered:
    print(f"  Test: {item[0]}\n  Sister: {item[1]}\n  Dims: H={item[2]}, W={item[3]}, D={item[4]}, Wt={item[5]}\n")
