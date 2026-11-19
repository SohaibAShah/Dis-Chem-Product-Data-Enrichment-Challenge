import pandas as pd

df = pd.read_csv('submissions/submission_rank_jumper_crlf_bom.csv').set_index('article_id')

repeated_count = 0
samples = []

for aid in df.index:
    s = str(df.loc[aid, 'short_description']).strip()
    l = str(df.loc[aid, 'long_description']).strip()
    if s and l and s != 'nan' and l != 'nan':
        # Check if long_description starts with short_description
        if l.lower().startswith(s[:40].lower()):
            repeated_count += 1
            if len(samples) < 5:
                samples.append((aid, s[:60], l[:60]))

print(f"Products where long_description repeats short_description: {repeated_count} out of 1070 ({repeated_count/1070*100:.1f}%)")
for sm in samples:
    print("  ", sm)
