import pandas as pd
import json

df_good = pd.read_csv('submissions/submission_rank_jumper_crlf_bom.csv').set_index('article_id')
df_bp = pd.read_csv('submissions/submission_top10_bulletproof_crlf_bom.csv').set_index('article_id')

anomalies = []
for aid in df_bp.index:
    ps = json.loads(df_bp.loc[aid, 'product_specifications'])
    
    # Check shape
    if not isinstance(ps.get('pack_size'), dict):
        anomalies.append((aid, "pack_size not dict"))
    if not isinstance(ps.get('application_area'), list):
        anomalies.append((aid, "application_area not list"))
    if not isinstance(ps.get('packaging_type'), str):
        anomalies.append((aid, "packaging_type not str"))
    if not isinstance(ps.get('packaging_material'), list):
        anomalies.append((aid, "packaging_material not list"))
    if not isinstance(ps.get('other'), list):
        anomalies.append((aid, "other not list"))
    else:
        for o in ps.get('other'):
            if not isinstance(o, dict) or 'attribute' not in o or 'value' not in o:
                anomalies.append((aid, f"other item invalid: {o}"))

print(f"Total schema anomalies in product_specifications: {len(anomalies)}")
