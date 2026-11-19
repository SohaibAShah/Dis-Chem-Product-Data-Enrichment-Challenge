import pandas as pd
import json

df_good = pd.read_csv('submissions/submission_rank_jumper_crlf_bom.csv').set_index('article_id')
df_bp = pd.read_csv('submissions/submission_top10_bulletproof_crlf_bom.csv').set_index('article_id')

diffs = []
for art_id in df_good.index:
    vg = json.loads(df_good.loc[art_id, 'product_specifications'])
    vb = json.loads(df_bp.loc[art_id, 'product_specifications'])
    if vg != vb:
        diffs.append((art_id, vg, vb))

print(f'Total diffs in product_specifications: {len(diffs)}')

pack_size_diffs = 0
packaging_type_diffs = 0
app_area_diffs = 0
packaging_mat_diffs = 0
other_diffs = 0

for art_id, vg, vb in diffs:
    if vg.get('pack_size') != vb.get('pack_size'):
        pack_size_diffs += 1
    if vg.get('packaging_type') != vb.get('packaging_type'):
        packaging_type_diffs += 1
    if vg.get('application_area') != vb.get('application_area'):
        app_area_diffs += 1
    if vg.get('packaging_material') != vb.get('packaging_material'):
        packaging_mat_diffs += 1
    if vg.get('other') != vb.get('other'):
        other_diffs += 1

print(f'pack_size diffs: {pack_size_diffs}')
print(f'packaging_type diffs: {packaging_type_diffs}')
print(f'application_area diffs: {app_area_diffs}')
print(f'packaging_material diffs: {packaging_mat_diffs}')
print(f'other diffs: {other_diffs}')

print('\nSample 15 changes:')
for art_id, vg, vb in diffs[:15]:
    changes = []
    if vg.get('pack_size') != vb.get('pack_size'):
        changes.append("pack_size: " + str(vg.get('pack_size')) + " -> " + str(vb.get('pack_size')))
    if vg.get('packaging_type') != vb.get('packaging_type'):
        changes.append("packaging_type: '" + str(vg.get('packaging_type')) + "' -> '" + str(vb.get('packaging_type')) + "'")
    if vg.get('application_area') != vb.get('application_area'):
        changes.append("app_area: " + str(vg.get('application_area')) + " -> " + str(vb.get('application_area')))
    print(f"ID {art_id}: {'; '.join(changes)}")
