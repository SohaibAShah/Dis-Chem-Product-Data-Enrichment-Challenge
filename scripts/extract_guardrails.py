import pypdf

reader = pypdf.PdfReader("product_enrichment_guardrail.pdf")
print("Total pages:", len(reader.pages))
for idx, page in enumerate(reader.pages):
    print(f"=== PAGE {idx+1} ===")
    print(page.extract_text())
