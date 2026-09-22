"""
Script to test downloading all pages of the 21 Sep 2026 Navhind Times ePaper edition
and merging them into a complete multi-page PDF using PyMuPDF (fitz).
"""

import requests
import fitz # PyMuPDF
from pathlib import Path

def harvest_complete_navhind_times():
    base_url_pattern = "https://epaper.navhindtimes.in/PageImages/pdf/2026/09/21/2181026-md-ga-{:02d}.pdf"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    }

    merged_pdf = fitz.open()
    downloaded_pages = []

    print("Fetching Navhind Times ePaper pages for 21 Sep 2026...")

    for page_num in range(1, 20): # Try up to 20 pages
        url = base_url_pattern.format(page_num)
        try:
            res = requests.get(url, headers=headers, timeout=10)
            if res.status_code == 200 and len(res.content) > 1024 and b"%PDF" in res.content[:1024]:
                page_doc = fitz.open(stream=res.content, filetype="pdf")
                merged_pdf.insert_pdf(page_doc)
                downloaded_pages.append((page_num, url, len(res.content)))
                print(f"  Page {page_num}: SUCCESS ({len(res.content)} bytes)")
            else:
                print(f"  Page {page_num}: Stopped (HTTP {res.status_code}, length {len(res.content)})")
                break
        except Exception as e:
            print(f"  Page {page_num}: Failed with error {e}")
            break

    output_dir = Path("data/epapers")
    output_dir.mkdir(parents=True, exist_ok=True)
    complete_pdf_path = output_dir / "SRC-PUB-NHT_2026-09-21_complete.pdf"

    if len(downloaded_pages) > 0:
        merged_pdf.save(str(complete_pdf_path))
        merged_pdf.close()
        print("\n==================================================")
        print(f"COMPLETE EDITION MERGED SUCCESSFULLY!")
        print(f"Total Pages Downloaded: {len(downloaded_pages)}")
        print(f"Saved Complete PDF to: {complete_pdf_path}")
        print(f"File Size: {complete_pdf_path.stat().st_size} bytes")
        
        # Verify page count of generated complete PDF
        verify_doc = fitz.open(str(complete_pdf_path))
        print(f"Verified PDF Page Count: {len(verify_doc)}")
        verify_doc.close()
        print("==================================================")
    else:
        print("No pages could be downloaded.")

if __name__ == "__main__":
    harvest_complete_navhind_times()
