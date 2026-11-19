import zipfile
import xml.etree.ElementTree as ET

with zipfile.ZipFile("columns.docx") as z:
    xml_content = z.read("word/document.xml")
    root = ET.fromstring(xml_content)
    text = "".join(root.itertext())
    print("=== columns.docx ===")
    print(text)
