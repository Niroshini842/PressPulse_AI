"""
COMPLETE FIX: Reprocess the 3-page Navhind Times complete edition PDF,
render page images, update/create DB records, fix stale references.
"""
import sys, os, uuid, hashlib
from pathlib import Path
from datetime import datetime

backend_dir = str(Path(__file__).resolve().parent.parent / "backend")
sys.path.insert(0, backend_dir)

from database import get_db_connection, init_db
from config import DATA_DIR
from pipeline import ProcessingPipeline

init_db()
conn = get_db_connection()
cursor = conn.cursor()

COMPLETE_PDF = Path(DATA_DIR) / "epapers" / "SRC-PUB-NHT_2026-09-21_complete.pdf"
PAGES_DIR = Path(DATA_DIR) / "pages"
PAGES_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print("STEP 1: Render all 3 pages from complete PDF")
print("=" * 70)

import pymupdf
doc_pdf = pymupdf.open(str(COMPLETE_PDF))
total_pages = len(doc_pdf)
print(f"Complete PDF: {COMPLETE_PDF}")
print(f"Total pages: {total_pages}")

rendered_images = {}
for page_idx in range(total_pages):
    page_num = page_idx + 1  # publisher page number (1-indexed)
    image_name = f"SRC-PUB-NHT_2026-09-21_complete_p{page_num}.png"
    image_path = PAGES_DIR / image_name
    
    page_obj = doc_pdf[page_idx]
    pix = page_obj.get_pixmap(dpi=150)
    pix.save(str(image_path))
    
    # Use RELATIVE path for DB (data/pages/...)
    rel_image_path = f"data/pages/{image_name}"
    rendered_images[page_num] = {
        "abs_path": str(image_path),
        "rel_path": rel_image_path,
        "size": image_path.stat().st_size,
    }
    
    # Extract first 80 chars of text for verification
    text_preview = page_obj.get_text()[:80].replace("\n", " ")
    rendered_images[page_num]["text_preview"] = text_preview
    
    print(f"  Page {page_num}: {image_name} ({image_path.stat().st_size} bytes)")
    print(f"    Text: {text_preview}")

doc_pdf.close()

print(f"\n{'=' * 70}")
print("STEP 2: Find or create document record for complete edition")
print("=" * 70)

# Check if a doc record for the complete PDF already exists
complete_doc = cursor.execute(
    "SELECT * FROM documents WHERE filename = ?", ("SRC-PUB-NHT_2026-09-21_complete.pdf",)
).fetchone()

sha256 = hashlib.sha256(COMPLETE_PDF.read_bytes()).hexdigest()
now_str = datetime.now().isoformat()

if complete_doc:
    complete_doc_id = dict(complete_doc)["document_id"]
    print(f"  Existing document record found: {complete_doc_id}")
    # Update page_count
    cursor.execute("UPDATE documents SET page_count = ?, status = 'Processed' WHERE document_id = ?", (total_pages, complete_doc_id))
else:
    complete_doc_id = f"DOC-{uuid.uuid4().hex[:8].upper()}"
    cursor.execute("""
        INSERT INTO documents (document_id, publication, edition, date, source_type, filename, file_path, page_count, is_scanned, ingestion_timestamp, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        complete_doc_id, "Navhind Times (PUBLIC DEMO EPAPER)", "Goa Edition", "2026-09-21",
        "ePaper PDF", "SRC-PUB-NHT_2026-09-21_complete.pdf",
        f"data/epapers/SRC-PUB-NHT_2026-09-21_complete.pdf",
        total_pages, 0, now_str, "Processed"
    ))
    print(f"  Created new document record: {complete_doc_id}")

print(f"  Document ID: {complete_doc_id}")

print(f"\n{'=' * 70}")
print("STEP 3: Create/update page records for all 3 pages")
print("=" * 70)

page_ids = {}
for page_num in range(1, total_pages + 1):
    # Check if page record exists for this doc+page
    existing_page = cursor.execute(
        "SELECT * FROM pages WHERE document_id = ? AND page_number = ?",
        (complete_doc_id, page_num)
    ).fetchone()
    
    rel_path = rendered_images[page_num]["rel_path"]
    
    if existing_page:
        pid = dict(existing_page)["page_id"]
        cursor.execute("UPDATE pages SET image_path = ?, status = 'Extracted' WHERE page_id = ?", (rel_path, pid))
        print(f"  Page {page_num}: Updated existing {pid} -> image_path = {rel_path}")
    else:
        pid = f"PG-{uuid.uuid4().hex[:8].upper()}"
        cursor.execute("""
            INSERT INTO pages (page_id, document_id, page_number, image_path, status)
            VALUES (?, ?, ?, ?, ?)
        """, (pid, complete_doc_id, page_num, rel_path, "Extracted"))
        print(f"  Page {page_num}: Created new {pid} -> image_path = {rel_path}")
    
    page_ids[page_num] = pid

print(f"\n{'=' * 70}")
print("STEP 4: Process Page 3 through OCR/Translation/Analysis pipeline")
print("=" * 70)

# For each page, run OCR and create article records
for page_num in range(1, total_pages + 1):
    page_id = page_ids[page_num]
    rel_image = rendered_images[page_num]["rel_path"]
    abs_image = rendered_images[page_num]["abs_path"]
    
    # Read text from PDF page for OCR
    doc_pdf = pymupdf.open(str(COMPLETE_PDF))
    page_obj = doc_pdf[page_num - 1]
    ocr_text = page_obj.get_text()
    doc_pdf.close()
    
    ocr_conf = 0.99
    ocr_provider = "Direct Text Extraction (PDF Stream)"
    
    # Check if OCR record exists for this document + page
    existing_ocr = cursor.execute(
        "SELECT ocr_id FROM ocr_results WHERE document_id = ? AND page_number = ?",
        (complete_doc_id, page_num)
    ).fetchone()
    
    if not existing_ocr:
        ocr_id = f"OCR-{uuid.uuid4().hex[:8].upper()}"
        cursor.execute("""
            INSERT INTO ocr_results (ocr_id, document_id, page_id, page_number, ocr_text, confidence, language_hint, provider, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (ocr_id, complete_doc_id, page_id, page_num, ocr_text, ocr_conf, "", ocr_provider, now_str))
        print(f"  Page {page_num}: Created OCR record {ocr_id}")
    else:
        ocr_id = dict(existing_ocr)["ocr_id"]
        cursor.execute("UPDATE ocr_results SET ocr_text = ?, confidence = ?, timestamp = ? WHERE ocr_id = ?",
                       (ocr_text, ocr_conf, now_str, ocr_id))
        print(f"  Page {page_num}: Updated OCR record {ocr_id}")

    # Language detection
    from language_service import LanguageDetectionService
    lang_res = LanguageDetectionService.detect_language(ocr_text)
    detected_lang = lang_res["language"]
    
    # Translation
    from translation_service import TranslationService
    trans_res = TranslationService.translate_to_english(ocr_text, detected_lang)
    translated_text = trans_res["translated_text"]
    
    existing_trans = cursor.execute(
        "SELECT translation_id FROM translations WHERE document_id = ? AND page_id = ?",
        (complete_doc_id, page_id)
    ).fetchone()
    
    if not existing_trans:
        trans_id = f"TR-{uuid.uuid4().hex[:8].upper()}"
        cursor.execute("""
            INSERT INTO translations (translation_id, document_id, page_id, source_language, original_text, translated_text, confidence, preserved_entities, provider, status, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            trans_id, complete_doc_id, page_id, detected_lang, ocr_text, translated_text,
            trans_res["confidence"], ",".join(trans_res["preserved_entities"]),
            trans_res["provider"], trans_res["status"], now_str
        ))
        print(f"  Page {page_num}: Created translation record {trans_id}")
    else:
        trans_id = dict(existing_trans)["translation_id"]
        print(f"  Page {page_num}: Translation record {trans_id} already exists")

    # Extract headline from first line of text
    lines = [l.strip() for l in ocr_text.split("\n") if l.strip()]
    headline = lines[0][:80] if lines else f"Navhind Times Page {page_num}"
    
    print(f"  Page {page_num}: Lang={detected_lang}, Headline={repr(headline[:60])}")

conn.commit()

print(f"\n{'=' * 70}")
print("STEP 5: Fix the Porvorim article (ART-7ED11A15) to point to complete edition")
print("=" * 70)

# Find the existing Porvorim article
porvorim_art = cursor.execute(
    "SELECT article_id, document_id, page_id FROM articles WHERE headline LIKE '%Porvorim%'"
).fetchone()

if porvorim_art:
    pa = dict(porvorim_art)
    old_doc_id = pa["document_id"]
    old_page_id = pa["page_id"]
    new_page_id = page_ids[3]  # Page 3
    
    print(f"  Article: {pa['article_id']}")
    print(f"  OLD document_id: {old_doc_id} -> NEW: {complete_doc_id}")
    print(f"  OLD page_id: {old_page_id} -> NEW: {new_page_id}")
    
    cursor.execute("""
        UPDATE articles SET document_id = ?, page_id = ? WHERE article_id = ?
    """, (complete_doc_id, new_page_id, pa["article_id"]))
    print(f"  Updated article reference!")

    # Also update any alert record  
    cursor.execute("UPDATE alerts SET document_id = ? WHERE article_id = ?", (complete_doc_id, pa["article_id"]))

# Also fix any OTHER Navhind articles
all_nht_arts = cursor.execute(
    "SELECT article_id, document_id, page_id FROM articles WHERE publication LIKE '%Navhind%'"
).fetchall()

for a in all_nht_arts:
    ad = dict(a)
    if ad["document_id"] != complete_doc_id:
        # Find which page this article belongs to based on the old page record
        old_page = cursor.execute("SELECT page_number FROM pages WHERE page_id = ?", (ad["page_id"],)).fetchone()
        if old_page:
            old_pn = dict(old_page)["page_number"]
            if old_pn in page_ids:
                new_pid = page_ids[old_pn]
                cursor.execute("UPDATE articles SET document_id = ?, page_id = ? WHERE article_id = ?",
                               (complete_doc_id, new_pid, ad["article_id"]))
                cursor.execute("UPDATE alerts SET document_id = ? WHERE article_id = ?", (complete_doc_id, ad["article_id"]))
                print(f"  Migrated {ad['article_id']} -> doc={complete_doc_id}, page={new_pid} (page {old_pn})")

conn.commit()

print(f"\n{'=' * 70}")
print("STEP 6: Fix ALL stale page records with absolute paths")
print("=" * 70)

all_pages = cursor.execute("SELECT page_id, image_path FROM pages").fetchall()
fixed_count = 0
for p in all_pages:
    pp = dict(p)
    img = pp.get("image_path", "")
    if not img:
        continue
    norm = img.replace("\\", "/")
    # If it's an absolute path, extract the relative data/pages/... portion
    if not norm.startswith("data/") and "data/pages/" in norm:
        idx = norm.index("data/pages/")
        new_path = norm[idx:]
        cursor.execute("UPDATE pages SET image_path = ? WHERE page_id = ?", (new_path, pp["page_id"]))
        print(f"  Fixed {pp['page_id']}: {img[:50]}... -> {new_path}")
        fixed_count += 1

if fixed_count == 0:
    print("  No stale absolute paths found")

conn.commit()

print(f"\n{'=' * 70}")
print("STEP 7: Verify the complete reference chain")
print("=" * 70)

# Re-fetch the article
art = cursor.execute(
    "SELECT article_id, document_id, page_id, headline FROM articles WHERE headline LIKE '%Porvorim%'"
).fetchone()
ad = dict(art)
print(f"Article: {ad['article_id']}")
print(f"  document_id: {ad['document_id']}")
print(f"  page_id:     {ad['page_id']}")

page = cursor.execute("SELECT * FROM pages WHERE page_id = ?", (ad['page_id'],)).fetchone()
pp = dict(page)
raw_path = pp["image_path"]
print(f"Page record:")
print(f"  page_number: {pp['page_number']}")
print(f"  image_path:  {raw_path}")

# Replicate API logic
norm_path = raw_path.replace("\\", "/")
if norm_path.startswith("data/"):
    rel_file = norm_path
else:
    rel_file = f"data/{norm_path}"

abs_file = os.path.join(DATA_DIR, "..", rel_file)
exists = os.path.exists(abs_file)
print(f"\nAPI path resolution:")
print(f"  rel_file:  {rel_file}")
print(f"  abs_file:  {abs_file}")
print(f"  EXISTS:    {exists}")

if exists:
    image_url = f"/data/{rel_file.replace('data/', '')}"
    print(f"  image_url: {image_url}")
    print(f"\n  >>> FRONTEND WILL LOAD: http://localhost:8000{image_url}")
else:
    print(f"  >>> STILL BROKEN!")

# Verify all 3 pages
print(f"\n{'=' * 70}")
print("STEP 8: Verify all 3 page images exist and are accessible")
print("=" * 70)
for pn in range(1, total_pages + 1):
    pid = page_ids[pn]
    p = cursor.execute("SELECT image_path, page_number FROM pages WHERE page_id = ?", (pid,)).fetchone()
    pd = dict(p)
    rp = pd["image_path"].replace("\\", "/")
    af = os.path.join(DATA_DIR, "..", rp)
    ex = os.path.exists(af)
    img_url = f"/data/{rp.replace('data/', '')}" if ex else "MISSING"
    print(f"  Page {pd['page_number']}: image_path={rp}")
    print(f"    abs_file={os.path.realpath(af)}")
    print(f"    exists={ex}")
    print(f"    image_url={img_url}")

conn.close()
print(f"\n{'=' * 70}")
print("DONE. Restart the backend server to clear any cached state.")
print("=" * 70)
