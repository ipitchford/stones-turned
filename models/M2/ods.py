"""Minimal ODS reader (no odfpy): first sheet -> list of rows of strings."""
import zipfile, xml.etree.ElementTree as ET
NS = {"table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0", "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
      "office": "urn:oasis:names:tc:opendocument:xmlns:office:1.0"}
T = "{%s}" % NS["table"]
def read(path, sheet=0):
    root = ET.fromstring(zipfile.ZipFile(path).read("content.xml"))
    tab = root.findall(".//table:table", NS)[sheet]
    rows = []
    for r in tab.findall("table:table-row", NS):
        rep = int(r.get(T + "number-rows-repeated", "1")); cells = []
        for c in r:
            n = int(c.get(T + "number-columns-repeated", "1"))
            v = c.get("{%s}value" % NS["office"]) or " ".join("".join(p.itertext()) for p in c.findall("text:p", NS))
            cells += [v] * min(n, 50)
        while cells and cells[-1] in ("", None): cells.pop()
        if cells: rows += [cells] * min(rep, 1)
    return rows
