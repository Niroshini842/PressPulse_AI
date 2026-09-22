import requests
import re
import pymupdf
import hashlib
from pathlib import Path

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
}

def inspect_navhind_pages():
    print("=" * 70)
    print("INSPECTING ALL PAGES OF NAVHIND TIMES TODAY EDITION")
    print("=" * 70 + "\n")

    base_url = "https://epaper.navhindtimes.in/"
    res = requests.get(base_url, headers=headers, timeout=10)

    # Search for all PDF page URLs
    pdf_matches = re.findall(r'href=["\'](https?://[^\s\'"]+/PageImages/pdf/[^\s\'"]+\.pdf)["\']', res.text, re.I)
    if not pdf_matches:
        pdf_matches = re.findall(r'(https?://epaper\.navhindtimes\.in/PageImages/pdf/[^\s\'"]+\.pdf)', res.text, re.I)

    print(f"Total Page PDF URLs found in portal HTML: {len(pdf_matches)}")
    for i, pdf_url in enumerate(pdf_matches):
        print(f"  Page {i+1} PDF: {pdf_url}")

    # If only 1 match was found in initial regex, check pattern: 2181026-md-ga-01.pdf, 2181026-md-ga-02.pdf, 2181026-md-ga-03.pdf...
    if pdf_matches:
        sample_url = pdf_matches[0]
        # Example pattern: https://epaper.navhindtimes.in/PageImages/pdf/2026/09/21/2181026-md-ga-01.pdf
        pattern = re.sub(r'-01\.pdf$', '-{:02d}.pdf', sample_url)

        print("\nChecking sequential page PDF availability:")
        for page_num in range(1, 15):
            page_url = pattern.format(page_num)
            try:
                p_res = requests.get(page_url, headers=headers, timeout=5)
                if p_res.status_code == 200 and "application/pdf" in p_res.headers.get("Content-Type", "").lower():
                    # Extract text using pymupdf to check for "Porvorim firing"
                    doc = pymupdf.open(stream=p_res.content, filetype="pdf")
                    page_text = doc[0].get_text() if len(doc) > 0 else ""
                    has_target_headline = "porvorim firing" in page_text.lower() or "gambling den" in page_text.lower()

                    print(f"  [OK] Page {page_num}: Status {p_res.status_code}, Size {len(p_res.content)} bytes | Target headline: {'FOUND!' if has_target_headline else 'No'}")
                    if has_target_headline:
                        print(f"       -> MATCHING TEXT SNIPPET: {page_text[:200]}...")
                else:
                    print(f"  [--] Page {page_num}: Status {p_res.status_code}")
            except Exception as e:
                print(f"  [ERR] Page {page_num}: {e}")

if __name__ == "__main__":
    inspect_navhind_pages()
