import pandas as pd
import re

unlab = pd.read_csv("unlabelled_data.csv")
test = pd.read_csv("Test_Masked.csv")

def get_base_id(rid):
    s = str(rid).strip()
    return s[:6] if len(s) == 9 else s

test['base_id'] = test['record_id'].apply(get_base_id)
unlab['base_id'] = unlab['record_id'].apply(get_base_id)

test_bases = set(test['base_id'])
unlab_sisters = unlab[unlab['base_id'].isin(test_bases)]

print("Comparing sister product names under same base_id:")
for b in list(test_bases)[:10]:
    t_names = test[test['base_id'] == b]['Product Name'].tolist()
    u_names = unlab[unlab['base_id'] == b]['Product Name'].tolist()
    if u_names:
        print(f"\nBase ID {b}:")
        print("  Test:", t_names)
        print("  Unlab:", u_names)
