import zipfile
import xml.etree.ElementTree as ET

with zipfile.ZipFile("columns.docx") as z:
    xml_content = z.read("word/document.xml")

tree = ET.fromstring(xml_content)
namespaces = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

paragraphs = []
for p in tree.iterfind('.//w:p', namespaces):
    texts = [node.text for node in p.iterfind('.//w:t', namespaces) if node.text]
    if texts:
        paragraphs.append("".join(texts))

print("=== PARAGRAPHS ===")
for p in paragraphs:
    print(p)

tables = []
for t in tree.iterfind('.//w:tbl', namespaces):
    table_data = []
    for row in t.iterfind('.//w:tr', namespaces):
        row_data = []
        for cell in row.iterfind('.//w:tc', namespaces):
            cell_texts = [node.text for node in cell.iterfind('.//w:t', namespaces) if node.text]
            row_data.append("".join(cell_texts))
        table_data.append(row_data)
    tables.append(table_data)

print("\n=== TABLES ===")
for i, table in enumerate(tables):
    print(f"\n--- Table {i+1} ---")
    for row in table:
        print(row)
