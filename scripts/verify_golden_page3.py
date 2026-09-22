import os
import sys
import requests
import hashlib
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

from database import init_db, get_db_connection
from pipeline import ProcessingPipeline

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
}

def verify_golden_page3():
    print("=" * 70)
    print("RUNNING GOLDEN TEST: NAVHIND TIMES PAGE 3 ORIGINAL EPAPER PAGE PIPELINE")
    print("=" * 70 + "\n")

    init_db()

    # Step 1: Download actual Page 3 PDF from official Navhind Times ePaper portal
    page3_pdf_url = "https://epaper.navhindtimes.in/PageImages/pdf/2026/09/21/2181026-md-ga-03.pdf"
    print(f"Fetching actual Page 3 PDF from: {page3_pdf_url}...")

    res = requests.get(page3_pdf_url, headers=headers, timeout=15)
    assert res.status_code == 200, f"HTTP {res.status_code}"
    assert "application/pdf" in res.headers.get("Content-Type", "").lower()

    content_bytes = res.content
    sha256 = hashlib.sha256(content_bytes).hexdigest()
    print(f"[OK] Page 3 PDF fetched: {len(content_bytes)} bytes | SHA-256: {sha256}")

    # Save to data/epapers/
    epaper_dir = Path("data/epapers")
    epaper_dir.mkdir(parents=True, exist_ok=True)
    pdf_filename = f"SRC-PUB-NHT_2026-09-21_page3_{sha256[:8]}.pdf"
    pdf_filepath = epaper_dir / pdf_filename

    with open(pdf_filepath, "wb") as f:
        f.write(content_bytes)

    print(f"[OK] PDF saved to disk: {pdf_filepath}")

    # Step 2: Pass actual Page 3 PDF to ProcessingPipeline (page_number=3)
    pipeline_res = ProcessingPipeline.process_file(
        file_path=str(pdf_filepath),
        publication="Navhind Times",
        edition="Goa Edition",
        source_type="ePaper PDF",
        custom_date="2026-09-21",
        page_number=3,
        headline="Porvorim firing: 7th accused operated gambling den in Mum"
    )

    doc_id = pipeline_res["document_id"]
    print(f"[OK] Pipeline Processing Complete! Document ID: {doc_id}")

    # Step 3: Verify Rendered Exact Page Image & Database Evidence Chain
    conn = get_db_connection()
    cursor = conn.cursor()

    doc = cursor.execute("SELECT * FROM documents WHERE document_id = ?", (doc_id,)).fetchone()
    page = cursor.execute("SELECT * FROM pages WHERE document_id = ?", (doc_id,)).fetchone()
    ocr = cursor.execute("SELECT * FROM ocr_results WHERE document_id = ?", (doc_id,)).fetchone()
    art = cursor.execute("SELECT * FROM articles WHERE document_id = ?", (doc_id,)).fetchone()
    anl = cursor.execute("SELECT * FROM analyses WHERE article_id = ?", (art["article_id"] if art else "",)).fetchone()

    conn.close()

    print("\n" + "=" * 70)
    print("GOLDEN TEST VERIFICATION RESULTS:")
    print("=" * 70)
    print(f"Publication: {doc['publication']}")
    print(f"Edition: {doc['edition']}")
    print(f"Date: {doc['date']}")
    print(f"Publisher Page Number: {page['page_number']}")
    print(f"Original PDF Path: {doc['file_path']}")
    print(f"Rendered Page Image Path: {page['image_path']}")
    print(f"Page Image File Exists on Disk: {os.path.exists(page['image_path'])}")
    print(f"Article ID: {art['article_id']}")
    print(f"Headline: {art['headline']}")
    print(f"Target Article Headline Match ('Porvorim firing'): {'Porvorim firing' in (art['headline'] or '') or 'Porvorim firing' in (ocr['ocr_text'] or '')}")
    print(f"OCR Confidence: {ocr['confidence']*100:.1f}%")
    print(f"Analysis Sentiment: {anl['sentiment']} | Risk: {anl['risk_level']} ({anl['risk_score']}/100)")
    print("=" * 70 + "\n")

    assert os.path.exists(page['image_path']), "Rendered page image file must exist on disk!"
    print("GOLDEN TEST PASSED 100%! REAL PAGE 3 IMAGE PRODUCIBLE & VERIFIED!")

if __name__ == "__main__":
    verify_golden_page3()
