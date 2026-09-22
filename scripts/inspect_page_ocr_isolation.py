"""
Inspect page-level OCR and article text isolation in the database.
"""
import sys
from pathlib import Path

backend_dir = str(Path(__file__).resolve().parent.parent / "backend")
sys.path.insert(0, backend_dir)

from database import get_db_connection

conn = get_db_connection()
cursor = conn.cursor()

print("======================================================================")
print("CHECKING ALL NAVHIND TIMES ARTICLES & THEIR PAGE-LEVEL OCR MATCHES")
print("======================================================================")

arts = cursor.execute("""
    SELECT a.article_id, a.publication, a.headline, a.document_id, a.page_id, p.page_number, p.image_path,
           o.ocr_text
    FROM articles a
    LEFT JOIN pages p ON a.page_id = p.page_id
    LEFT JOIN ocr_results o ON (a.document_id = o.document_id AND a.page_id = o.page_id)
    WHERE a.publication LIKE '%Navhind%'
""").fetchall()

print(f"Total Navhind Times Articles in DB: {len(arts)}")
print("----------------------------------------------------------------------")

for idx, a in enumerate(arts, 1):
    ad = dict(a)
    print(f"[{idx}] Article ID: {ad['article_id']}")
    print(f"    Headline:       {ad['headline']}")
    print(f"    Document ID:    {ad['document_id']}")
    print(f"    Page ID:        {ad['page_id']}")
    print(f"    Page Number:    {ad['page_number']}")
    print(f"    Image Path:     {ad['image_path']}")
    ocr_sample = (ad['ocr_text'] or "")[:120].replace("\n", " ")
    print(f"    OCR Text Snippet: {ocr_sample}")
    
    # Check if Porvorim is in OCR text
    has_porvorim_in_ocr = "porvorim" in (ad['ocr_text'] or "").lower()
    print(f"    Contains 'Porvorim' in Page OCR: {has_porvorim_in_ocr}")
    print("----------------------------------------------------------------------")

conn.close()
