import pandas as pd
import re

df = pd.read_csv('submissions/submission_rank_jumper_crlf_bom.csv').set_index('article_id')

all_caps = []
trailing_punct = []
double_spaces = []

for aid in df.index:
    name = str(df.loc[aid, 'online_name'])
    # check all caps words
    words = name.split()
    caps_words = [w for w in words if len(w) > 3 and w.isupper() and w not in ['PLUS', 'CARE', 'GOLD', 'BABY', 'KIDS', 'PURE', 'BODY', 'HAIR', 'FACE', 'MASS', 'HOME', 'SLIM', 'WASH', 'PACK']]
    if len(caps_words) >= 2:
        all_caps.append((aid, name))
    if re.search(r'[,;:-]$', name.strip()):
        trailing_punct.append((aid, name))
    if "  " in name:
        double_spaces.append((aid, name))

print(f"Names with multiple all-caps words: {len(all_caps)}")
for item in all_caps[:5]:
    print(" ", item)
print(f"Names with trailing punctuation: {len(trailing_punct)}")
for item in trailing_punct[:5]:
    print(" ", item)
print(f"Names with double spaces: {len(double_spaces)}")
