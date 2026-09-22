"""
Test headline parsing logic for ePaper pages.
"""
import pymupdf
from pathlib import Path

pdf_path = Path("data/epapers/SRC-PUB-NHT_2026-09-21_complete.pdf")
doc = pymupdf.open(str(pdf_path))

for idx in range(len(doc)):
    page_num = idx + 1
    text = doc[idx].get_text()
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    
    # Filter out page header junk
    candidates = []
    for l in lines:
        if len(l) > 10 and not any(skip in l.lower() for skip in ["monday", "september", "local", "page ", "rni no", "regd no", "volume ", "price "]):
            candidates.append(l)
            
    print(f"Page {page_num} top 5 headline candidates:")
    for c in candidates[:5]:
        print(f"  - {c}")

doc.close()
