with open("SampleSubmission.csv", "rb") as f:
    raw = f.read()
print("Sample raw:")
print("  Has CR (\\r)?", b"\r" in raw)
print("  Total newline count:", raw.count(b"\n"))
print("  Physical lines:", len(raw.split(b"\n")))
print("  Last 100 bytes:", raw[-100:])
