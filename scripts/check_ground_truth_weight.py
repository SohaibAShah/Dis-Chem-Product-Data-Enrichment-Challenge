import pandas as pd
import re

unlab = pd.read_csv("unlabelled_data.csv")

# Let's inspect rows with Weight in Specifications
unlab_specs = unlab['Specifications'].dropna()
weight_samples = []
for s in unlab_specs:
    if "weight" in s.lower():
        m_wt = re.search(r'<tr><td>Weight</td><td>(.*?)</td></tr>', s, re.I)
        m_ps = re.search(r'<tr><td>Pack Size</td><td>(.*?)</td></tr>', s, re.I)
        if m_wt and m_ps:
            weight_samples.append((m_wt.group(1), m_ps.group(1)))
            if len(weight_samples) >= 15:
                break

print("Weight vs Pack Size in Dis-Chem Specifications tables:")
for wt, ps in weight_samples:
    print(f"  Weight: {wt:15} | Pack Size: {ps}")
