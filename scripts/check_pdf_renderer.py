import sys
from pathlib import Path

pdf_path = Path("data/epapers/SRC-PUB-NHT_2026-09-21_3c597098.pdf")
if not pdf_path.exists():
    # Find any pdf in data/epapers
    pdfs = list(Path("data/epapers").glob("*.pdf"))
    if pdfs:
        pdf_path = pdfs[0]

print(f"Testing PDF rendering for: {pdf_path}")

try:
    import fitz # PyMuPDF
    print("[OK] PyMuPDF (fitz) is installed!")
    doc = fitz.open(str(pdf_path))
    print(f"  Page count: {len(doc)}")
    for i, page in enumerate(doc):
        pix = page.get_pixmap(dpi=150)
        img_file = f"data/epapers/navhind_page_{i+1}.png"
        pix.save(img_file)
        print(f"  Rendered Page {i+1} -> {img_file} (Dimensions: {pix.width}x{pix.height})")

except ImportError:
    print("[INFO] fitz (PyMuPDF) not installed. Checking pdf2image / pypdfium2 / pdfplumber...")
    try:
        import pdf2image
        print("[OK] pdf2image installed")
    except ImportError:
        print("[INFO] pdf2image not installed")
    try:
        import pypdfium2
        print("[OK] pypdfium2 installed")
    except ImportError:
        print("[INFO] pypdfium2 not installed")
