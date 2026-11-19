import pandas as pd
import json

df_good = pd.read_csv('submissions/submission_rank_jumper_crlf_bom.csv').set_index('article_id')
df_bp = pd.read_csv('submissions/submission_top10_bulletproof_crlf_bom.csv').set_index('article_id')

print('Comparing submission_rank_jumper (0.5347) vs submission_top10_bulletproof...')
for col in df_good.columns:
    diff_count = 0
    diffs = []
    for art_id in df_good.index:
        v_good = str(df_good.loc[art_id, col])
        v_bp = str(df_bp.loc[art_id, col])
        if v_good != v_bp:
            diff_count += 1
            if len(diffs) < 3:
                diffs.append((art_id, v_good, v_bp))
    print(f'Column {col}: {diff_count} diffs')
    if diff_count > 0:
        for art_id, vg, vbp in diffs:
            print(f'   ID {art_id}:')
            print(f'     GOOD: {vg[:100]}')
            print(f'     BAD : {vbp[:100]}')

