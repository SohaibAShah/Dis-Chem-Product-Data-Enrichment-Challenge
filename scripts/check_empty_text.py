import pandas as pd

df = pd.read_csv('submissions/submission_rank_jumper_crlf_bom.csv')
for col in ['online_name', 'short_description', 'long_description']:
    empty_cnt = (df[col].isna() | (df[col].astype(str).str.strip() == '')).sum()
    print(f"{col} empty count: {empty_cnt}")
