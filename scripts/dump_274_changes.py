import pandas as pd
import json

df_good = pd.read_csv('submissions/submission_rank_jumper_crlf_bom.csv').set_index('article_id')
df_bp = pd.read_csv('submissions/submission_top10_bulletproof_crlf_bom.csv').set_index('article_id')

with open('scripts/all_274_spec_changes.txt', 'w', encoding='utf-8') as f:
    for art_id in df_good.index:
        vg = json.loads(df_good.loc[art_id, 'product_specifications'])
        vb = json.loads(df_bp.loc[art_id, 'product_specifications'])
        if vg != vb:
            f.write(f"=== Article {art_id} ===\n")
            f.write(f"GOOD: {json.dumps(vg, ensure_ascii=False)}\n")
            f.write(f"BAD : {json.dumps(vb, ensure_ascii=False)}\n\n")

print("Dumped all 274 changes to scripts/all_274_spec_changes.txt")
