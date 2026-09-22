"""
Inspect PyMuPDF page-by-page text extraction for complete edition PDF.
"""
import pymupdf
from pathlib import Path

pdf_path = Path("data/epapers/SRC-PUB-NHT_2026-09-21_complete.pdf")
doc = pymupdf.open(str(pdf_path))

print(f"Total pages in {pdf_path.name}: {len(doc)}")
print("=" * 70)

for idx in range(len(doc)):
    page_num = idx + 1
    page = doc[idx]
    text = page.get_text().strip()
    print(f"\n--- PAGE {page_num} (Index {idx}) ---")
    print(f"Text Length: {len(text)} chars")
    print(f"First 200 chars:\n{text[:200]}")
    print(f"Contains 'Porvorim': {'porvorim' in text.lower()}")
    print("-" * 70)

doc.close()
