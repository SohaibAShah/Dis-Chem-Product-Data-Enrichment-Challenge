import os
from google import genai
from google.genai import types

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    bashrc_path = os.path.expanduser("~/.bashrc")
    with open(bashrc_path) as f:
        for line in f:
            if line.startswith("export GEMINI_API_KEY="):
                api_key = line.split("=", 1)[1].strip().strip('"').strip("'")
                break

client = genai.Client(api_key=api_key)

print("Calling gemini-3.5-flash with thinking_budget=0...", flush=True)
res = client.models.generate_content(
    model="gemini-3.5-flash",
    contents="Say 'gemini-3.5-flash OK'",
    config=types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(thinking_budget=0)
    )
)
print("Response:", res.text.strip(), flush=True)

print("Calling gemini-3.5-flash-lite...", flush=True)
res_lite = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Say 'gemini-3.5-flash-lite OK'"
)
print("Response:", res_lite.text.strip(), flush=True)
