import json
import pandas as pd

with open("submission_format.json") as f:
    format_spec = json.load(f)

print("format_spec loaded successfully.")
print("Required columns:", format_spec["required_columns"])
print("Field formats:")
for k, v in format_spec["field_formats"].items():
    print(f"  {k}: empty_value={v.get('empty_value')}")
