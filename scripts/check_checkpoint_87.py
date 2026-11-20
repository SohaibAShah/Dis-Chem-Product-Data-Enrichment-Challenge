import pandas as pd
import sys
sys.path.append('.')
sys.path.append('scripts')
from mapped_descriptions import DESCRIPTIONS

df = pd.read_csv("submissions/checkpoint_test_pred.csv")
print("Total rows in checkpoint:", len(df))

found = 0
in_checkpoint = []
for aid in DESCRIPTIONS:
    match = df[df['article_id'] == aid]
    if len(match) > 0:
        found += 1
        row = match.iloc[0]
        s = str(row.get('short_description', ''))
        l = str(row.get('long_description', ''))
        in_checkpoint.append((aid, s[:40], l[:40]))

print(f"Of the 87 missing articles, how many are in checkpoint_test_pred.csv? {found} out of {len(DESCRIPTIONS)}")
for it in in_checkpoint[:10]:
    print(" ", it)
