"""
COMPLETE TRACE: Exact evidence API path resolution for the Navhind Times article.
Then: Fix the broken reference chain + reprocess from complete PDF.
"""
import sys, os
from pathlib import Path

backend_dir = str(Path(__file__).resolve().parent.parent / "backend")
sys.path.insert(0, backend_dir)

from database import get_db_connection
from config import DATA_DIR

conn = get_db_connection()
cursor = conn.cursor()

print("=" * 70)
print("DATA_DIR =", DATA_DIR)
print("Resolved DATA_DIR =", os.path.realpath(DATA_DIR))
print("=" * 70)

# Find the Porvorim article
art = cursor.execute(
    "SELECT article_id, document_id, page_id, headline, publication FROM articles WHERE headline LIKE '%Porvorim%'"
).fetchone()

if not art:
    print("No Porvorim article found!")
    art = cursor.execute(
        "SELECT article_id, document_id, page_id, headline, publication FROM articles WHERE publication LIKE '%Navhind%' LIMIT 1"
    ).fetchone()

if art:
    ad = dict(art)
    print(f"\nARTICLE: {ad['article_id']}")
    print(f"  headline:    {ad['headline'][:70]}")
    print(f"  document_id: {ad['document_id']}")
    print(f"  page_id:     {ad['page_id']}")

    # Get page record
    page = cursor.execute("SELECT * FROM pages WHERE page_id = ?", (ad['page_id'],)).fetchone()
    if page:
        pp = dict(page)
        raw_path = pp.get("image_path", "")
        print(f"\nPAGE RECORD:")
        print(f"  page_id:     {pp['page_id']}")
        print(f"  page_number: {pp['page_number']}")
        print(f"  image_path:  {raw_path}")

        # Replicate exact API logic from main.py lines 694-711
        norm_path = raw_path.replace("\\", "/")
        print(f"\n--- API PATH RESOLUTION (replicating main.py logic) ---")
        print(f"  norm_path:   {norm_path}")
        print(f"  starts with 'data/': {norm_path.startswith('data/')}")

        if norm_path.startswith("data/"):
            rel_file = norm_path
        else:
            rel_file = f"data/{norm_path}"

        print(f"  rel_file:    {rel_file}")

        abs_file = os.path.join(DATA_DIR, "..", rel_file)
        abs_file_resolved = os.path.realpath(abs_file)
        print(f"  abs_file:    {abs_file}")
        print(f"  resolved:    {abs_file_resolved}")
        print(f"  EXISTS:      {os.path.exists(abs_file)}")
        print(f"  IS_FILE:     {os.path.isfile(abs_file) if os.path.exists(abs_file) else 'N/A'}")

        # What the API would return
        if os.path.exists(abs_file) and os.path.isfile(abs_file):
            image_url = f"/data/{rel_file.replace('data/', '')}"
            print(f"\n  API returns image_url: {image_url}")
        else:
            print(f"\n  API returns image_url: None  <--- THIS IS WHY THE UI SHOWS 'UNAVAILABLE'")

        # Where is the ACTUAL rendered image?
        print(f"\n--- ACTUAL FILES ON DISK ---")
        pages_dir = Path(DATA_DIR) / "pages"
        if pages_dir.exists():
            nht_files = sorted([f for f in pages_dir.iterdir() if "NHT" in f.name])
            for f in nht_files:
                print(f"  {f.name}  ({f.stat().st_size} bytes)")
            if not nht_files:
                print("  No NHT files found in data/pages/")
        else:
            print(f"  {pages_dir} does not exist")

    # Get the document record
    doc = cursor.execute("SELECT * FROM documents WHERE document_id = ?", (ad['document_id'],)).fetchone()
    if doc:
        dd = dict(doc)
        print(f"\nDOCUMENT RECORD:")
        print(f"  document_id: {dd['document_id']}")
        print(f"  filename:    {dd['filename']}")
        print(f"  file_path:   {dd['file_path']}")
        print(f"  page_count:  {dd['page_count']}")

# Check complete PDF existence
print(f"\n--- COMPLETE EDITION PDF ---")
complete_pdf = Path(DATA_DIR) / "epapers" / "SRC-PUB-NHT_2026-09-21_complete.pdf"
print(f"  Path: {complete_pdf}")
print(f"  Exists: {complete_pdf.exists()}")
if complete_pdf.exists():
    print(f"  Size: {complete_pdf.stat().st_size} bytes")

conn.close()
