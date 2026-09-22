import pymupdf
import requests
import re
from pathlib import Path

epaper_dir = Path("data/epapers")

def inspect_pdfs():
    print("=" * 70)
    print("INSPECTING DOWNLOADED PDF ARTIFACT PAGE COUNTS & PUBLISHER STRUCTURE")
    print("=" * 70 + "\n")

    pdf_files = list(epaper_dir.glob("*.pdf"))
    for pdf_file in pdf_files:
        try:
            doc = pymupdf.open(str(pdf_file))
            print(f"File: {pdf_file.name}")
            print(f"  Path: {pdf_file}")
            print(f"  File Size: {pdf_file.stat().st_size} bytes")
            print(f"  PDF Page Count: {len(doc)}")
            if len(doc) > 0:
                print(f"  Page 1 Dimensions: {doc[0].rect.width} x {doc[0].rect.height}")
                print(f"  Page 1 First 100 chars text: {doc[0].get_text()[:100].strip()!r}")
            print("-" * 50)
        except Exception as e:
            print(f"File: {pdf_file.name} -> Error: {e}")

    print("\n" + "=" * 70)
    print("CHECKING NAVHIND TIMES PUBLISHER EDITION PDF STRUCTURE")
    print("=" * 70)

    # Inspect publisher HTML for full edition vs per-page PDFs
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    }
    url = "https://epaper.navhindtimes.in/"
    res = requests.get(url, headers=headers, timeout=10)

    full_pdf_links = re.findall(r'href=["\'](https?://[^\s\'"]+\.pdf)["\']', res.text, re.I)
    print(f"PDF links discovered on Navhind Times portal: {len(full_pdf_links)}")
    for link in full_pdf_links:
        print(f"  * {link}")

if __name__ == "__main__":
    inspect_pdfs()
