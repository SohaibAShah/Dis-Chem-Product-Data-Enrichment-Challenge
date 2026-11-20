import pandas as pd

df_good = pd.read_csv("submissions/submission_rank_jumper_crlf_bom.csv")
df_v2 = pd.read_csv("submissions/submission_v2_text_enhanced_crlf_bom.csv")

def find_non_ascii(df):
    non_ascii_chars = set()
    for col in df.columns:
        for val in df[col]:
            s = str(val)
            for ch in s:
                if ord(ch) > 127:
                    non_ascii_chars.add((ch, hex(ord(ch)), ord(ch)))
    return non_ascii_chars

print("Non-ascii chars in GOOD:")
print(sorted(find_non_ascii(df_good)))

print("\nNon-ascii chars in V2:")
print(sorted(find_non_ascii(df_v2)))
