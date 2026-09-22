"""
Clean orphan/duplicate old Navhind Times pages & documents so only the complete edition remains.
"""
import sys
from pathlib import Path

backend_dir = str(Path(__file__).resolve().parent.parent / "backend")
sys.path.insert(0, backend_dir)

from database import get_db_connection

conn = get_db_connection()
cursor = conn.cursor()

print("======================================================================")
print("CLEANING ORPHAN NAVHIND TIMES PAGES & DOCUMENTS")
print("======================================================================")

# Delete pages and documents that are NOT part of the complete edition (DOC-NHT-20260921)
cursor.execute("DELETE FROM pages WHERE document_id != 'DOC-NHT-20260921' AND document_id IN (SELECT document_id FROM documents WHERE publication LIKE '%Navhind%')")
cursor.execute("DELETE FROM ocr_results WHERE document_id != 'DOC-NHT-20260921' AND document_id IN (SELECT document_id FROM documents WHERE publication LIKE '%Navhind%')")
cursor.execute("DELETE FROM translations WHERE document_id != 'DOC-NHT-20260921' AND document_id IN (SELECT document_id FROM documents WHERE publication LIKE '%Navhind%')")
cursor.execute("DELETE FROM documents WHERE document_id != 'DOC-NHT-20260921' AND publication LIKE '%Navhind%'")

# Also clean up publication name in documents table from "Navhind Times (PUBLIC DEMO EPAPER)" to "Navhind Times"
cursor.execute("UPDATE documents SET publication = 'Navhind Times' WHERE publication LIKE '%Navhind%'")
cursor.execute("UPDATE sources SET publication = 'Navhind Times' WHERE publication LIKE '%Navhind%'")
cursor.execute("UPDATE articles SET publication = 'Navhind Times' WHERE publication LIKE '%Navhind%'")

conn.commit()

pages = cursor.execute("SELECT page_id, page_number, image_path, document_id FROM pages WHERE document_id = 'DOC-NHT-20260921' ORDER BY page_number ASC").fetchall()
print(f"Remaining Navhind Times pages in DB: {len(pages)}")
for p in pages:
    pd = dict(p)
    print(f"  Page {pd['page_number']}: page_id={pd['page_id']} -> image_path={pd['image_path']}")

conn.close()
print("======================================================================")
print("CLEANUP COMPLETE!")
print("======================================================================")
