import pandas as pd
import re

def parse_html_table(html_str):
    if pd.isna(html_str) or not str(html_str).strip() or "<table" not in str(html_str).lower():
        return {}
    # Simple regex extraction for <td>key</td><td>val</td>
    pairs = re.findall(r"<td>(.*?)</td>\s*<td>(.*?)</td>", str(html_str), re.IGNORECASE | re.DOTALL)
    result = {}
    for k, v in pairs:
        k_clean = re.sub(r"<.*?>", "", k).strip()
        v_clean = re.sub(r"<.*?>", "", v).strip()
        if v_clean and v_clean != "[MASKED]":
            result[k_clean] = v_clean
    return result

inp_df = pd.read_csv("template_input.csv")
for idx, row in inp_df.iterrows():
    specs = parse_html_table(row["Specifications"])
    if specs:
        print(f"ID {row['record_id']} unmasked table items:")
        for k, v in specs.items():
            print(f"  {k} -> {v}")
