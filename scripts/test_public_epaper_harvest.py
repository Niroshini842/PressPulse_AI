import os
import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

from database import init_db, get_db_connection
from epaper_service import EPaperIngestionService

def test_public_epaper_harvest():
    print("=" * 70)
    print("TESTING PUBLIC DEMO EPAPER HARVESTING (NAVHIND TIMES)")
    print("=" * 70 + "\n")

    init_db()
    res = EPaperIngestionService.harvest_single_source("SRC-PUB-NHT")
    print("Harvest Result:")
    for k, v in res.items():
        print(f"  {k}: {v}")

    print("\n" + "=" * 70)
    print("VERIFYING DATABASE & EVIDENCE RECORD")
    print("=" * 70)

    conn = get_db_connection()
    cursor = conn.cursor()

    src = cursor.execute("SELECT * FROM sources WHERE source_id = 'SRC-PUB-NHT'").fetchone()
    print("\nUpdated Source Status in DB:")
    if src:
        for k in src.keys():
            print(f"  {k}: {src[k]}")

    if res.get("document_id"):
        doc_id = res["document_id"]
        doc = cursor.execute("SELECT * FROM documents WHERE document_id = ?", (doc_id,)).fetchone()
        art = cursor.execute("SELECT * FROM articles WHERE document_id = ?", (doc_id,)).fetchone()
        ocr = cursor.execute("SELECT * FROM ocr_results WHERE document_id = ?", (doc_id,)).fetchone()
        trans = cursor.execute("SELECT * FROM translations WHERE document_id = ?", (doc_id,)).fetchone()
        anl = cursor.execute("SELECT * FROM analyses WHERE article_id = ?", (art["article_id"] if art else "",)).fetchone()


        print("\nPipeline Verification:")
        print(f"  Document Record: {doc['document_id'] if doc else 'None'} ({doc['filename'] if doc else ''})")
        print(f"  Article Record: {art['article_id'] if art else 'None'} (Headline: {art['headline'] if art else ''})")
        print(f"  OCR Text Present: {bool(ocr and ocr['ocr_text'])} (Length: {len(ocr['ocr_text']) if ocr else 0})")
        print(f"  Translation Present: {bool(trans and trans['translated_text'])}")
        print(f"  Analysis Present: {bool(anl)} (Risk: {anl['risk_level'] if anl else ''})")

    conn.close()

if __name__ == "__main__":
    test_public_epaper_harvest()
