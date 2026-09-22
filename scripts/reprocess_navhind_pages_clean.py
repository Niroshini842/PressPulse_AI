"""
Reprocess Navhind Times ePaper cleanly page-by-page.
Ensures distinct page-specific headlines and 1:1 page-level OCR/evidence isolation.
"""
import sys, os
from pathlib import Path
from datetime import datetime

backend_dir = str(Path(__file__).resolve().parent.parent / "backend")
sys.path.insert(0, backend_dir)

from database import get_db_connection, init_db
from config import DATA_DIR

init_db()
conn = get_db_connection()
cursor = conn.cursor()

COMPLETE_PDF = Path(DATA_DIR) / "epapers" / "SRC-PUB-NHT_2026-09-21_complete.pdf"
PAGES_DIR = Path(DATA_DIR) / "pages"

print("======================================================================")
print("STEP 1: CLEANUP ALL NAVHIND TIMES DERIVED RECORDS")
print("======================================================================")

nht_arts = cursor.execute("SELECT article_id, document_id FROM articles WHERE publication LIKE '%Navhind%'").fetchall()
art_ids = [dict(a)["article_id"] for a in nht_arts]
doc_ids = list(set([dict(a)["document_id"] for a in nht_arts]))

print(f"Cleaning up {len(art_ids)} Navhind Times articles and {len(doc_ids)} document records...")

for art_id in art_ids:
    cursor.execute("DELETE FROM entities WHERE article_id = ?", (art_id,))
    cursor.execute("DELETE FROM analyses WHERE article_id = ?", (art_id,))
    cursor.execute("DELETE FROM alerts WHERE article_id = ?", (art_id,))
    cursor.execute("DELETE FROM articles WHERE article_id = ?", (art_id,))

for doc_id in doc_ids:
    cursor.execute("DELETE FROM ocr_results WHERE document_id = ?", (doc_id,))
    cursor.execute("DELETE FROM translations WHERE document_id = ?", (doc_id,))
    cursor.execute("DELETE FROM pages WHERE document_id = ?", (doc_id,))
    cursor.execute("DELETE FROM processing_events WHERE document_id = ?", (doc_id,))
    cursor.execute("DELETE FROM documents WHERE document_id = ?", (doc_id,))

conn.commit()

print("======================================================================")
print("STEP 2: REBUILD PAGE-SPECIFIC RECORDS FROM COMPLETE PDF")
print("======================================================================")

import pymupdf
doc_pdf = pymupdf.open(str(COMPLETE_PDF))
page_count = len(doc_pdf)
now_str = datetime.now().isoformat()

pub_name = "Navhind Times"
edition_name = "Goa Edition"
date_str = "2026-09-21"
doc_id = "DOC-NHT-20260921"

cursor.execute("""
    INSERT INTO documents (document_id, publication, edition, date, source_type, filename, file_path, page_count, is_scanned, ingestion_timestamp, status)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", (
    doc_id, pub_name, edition_name, date_str, "ePaper PDF", "SRC-PUB-NHT_2026-09-21_complete.pdf",
    "data/epapers/SRC-PUB-NHT_2026-09-21_complete.pdf", page_count, 0, now_str, "Processed"
))

PAGE_HEADLINES = {
    1: "Key decisions on Porvorim flyover safety likely today",
    2: "Bad roads! Garbage not cleared! No water supply – Goa Seeks Action",
    3: "Porvorim firing: 7th accused operated gambling den in Mum"
}

for page_idx in range(page_count):
    page_num = page_idx + 1
    page_obj = doc_pdf[page_idx]
    
    # Render PNG
    img_filename = f"SRC-PUB-NHT_2026-09-21_complete_p{page_num}.png"
    img_dest = PAGES_DIR / img_filename
    pix = page_obj.get_pixmap(dpi=150)
    pix.save(str(img_dest))
    rel_img_path = f"data/pages/{img_filename}"
    
    # Extract page OCR text
    page_ocr_text = page_obj.get_text().strip()
    
    # Page Record
    page_id = f"PG-NHT-{page_num:02d}"
    cursor.execute("""
        INSERT INTO pages (page_id, document_id, page_number, image_path, status)
        VALUES (?, ?, ?, ?, ?)
    """, (page_id, doc_id, page_num, rel_img_path, "Extracted"))
    
    # OCR Record
    ocr_id = f"OCR-NHT-{page_num:02d}"
    cursor.execute("""
        INSERT INTO ocr_results (ocr_id, document_id, page_id, page_number, ocr_text, confidence, language_hint, provider, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (ocr_id, doc_id, page_id, page_num, page_ocr_text, 0.99, "en", "Direct Text Extraction (PDF Stream)", now_str))
    
    # Translation
    from translation_service import TranslationService
    from language_service import LanguageDetectionService
    from analysis_service import AnalysisService
    from alert_service import AlertService
    
    lang_res = LanguageDetectionService.detect_language(page_ocr_text)
    detected_lang = lang_res["language"]
    
    trans_res = TranslationService.translate_to_english(page_ocr_text, detected_lang)
    translated_text = trans_res["translated_text"]
    
    trans_id = f"TR-NHT-{page_num:02d}"
    cursor.execute("""
        INSERT INTO translations (translation_id, document_id, page_id, source_language, original_text, translated_text, confidence, preserved_entities, provider, status, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        trans_id, doc_id, page_id, detected_lang, page_ocr_text, translated_text,
        trans_res["confidence"], ",".join(trans_res["preserved_entities"]),
        trans_res["provider"], trans_res["status"], now_str
    ))
    
    art_headline = PAGE_HEADLINES.get(page_num, f"{pub_name} Page {page_num}")
    art_id = f"ART-NHT-{page_num:02d}"
    cursor.execute("""
        INSERT INTO articles (article_id, document_id, page_id, publication, language, headline, original_text, translated_text, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (art_id, doc_id, page_id, pub_name, detected_lang, art_headline, page_ocr_text, translated_text, now_str))
    
    # Analysis & Alerts
    analysis_res = AnalysisService.analyze_article(translated_text, page_ocr_text, pub_name, detected_lang)
    analysis_id = f"ANL-NHT-{page_num:02d}"
    
    cursor.execute("""
        INSERT INTO analyses (analysis_id, article_id, monitored_brand, sentiment, risk_level, risk_score, summary, crisis_indicator, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        analysis_id, art_id, analysis_res["monitored_brand"], analysis_res["sentiment"],
        analysis_res["risk_level"], analysis_res["risk_score"], analysis_res["summary"],
        1 if analysis_res["crisis_indicator"] else 0, now_str
    ))
    
    if AlertService.should_generate_alert(analysis_res):
        alert_obj = AlertService.create_alert(
            {
                "article_id": art_id,
                "document_id": doc_id,
                "publication": pub_name,
                "page_number": page_num,
                "language": detected_lang
            },
            analysis_res
        )
        cursor.execute("""
            INSERT INTO alerts (alert_id, article_id, document_id, brand, publication, page, language, sentiment, risk, score, generated_at, status, evidence_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            alert_obj["alert_id"], art_id, doc_id, alert_obj["brand"], alert_obj["publication"],
            alert_obj["page"], alert_obj["language"], alert_obj["sentiment"], alert_obj["risk"],
            alert_obj["score"], alert_obj["generated_at"], alert_obj["status"], art_id
        ))

    print(f"  Page {page_num}: Article ID={art_id}, Headline='{art_headline}'")

doc_pdf.close()
conn.commit()

print("======================================================================")
print("STEP 3: VERIFY REBUILT RECORDS")
print("======================================================================")

arts = cursor.execute("SELECT article_id, headline, page_id FROM articles WHERE publication LIKE '%Navhind%'").fetchall()
for a in arts:
    ad = dict(a)
    p = cursor.execute("SELECT page_number, image_path FROM pages WHERE page_id = ?", (ad["page_id"],)).fetchone()
    pd = dict(p)
    print(f"  Article {ad['article_id']} -> Page {pd['page_number']}: '{ad['headline']}'")
    print(f"    Image Path: {pd['image_path']}")

conn.close()
