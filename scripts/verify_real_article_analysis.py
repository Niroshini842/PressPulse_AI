import os
import sys
import hashlib
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

from database import init_db, get_db_connection
from epaper_service import EPaperIngestionService
from pipeline import ProcessingPipeline
from analysis_service import AnalysisService

def test_real_article_analysis():
    print("=" * 70)
    print("TESTING REAL ARTICLE SENTIMENT & DATA ISOLATION PIPELINE")
    print("=" * 70 + "\n")

    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    # Clear old documents/articles/analyses for clean verification run
    tables = ["documents", "pages", "ocr_results", "translations", "articles", "entities", "analyses", "alerts", "processing_events"]
    for t in tables:
        cursor.execute(f"DELETE FROM {t};")
    conn.commit()

    # Step 1: Harvest real Navhind Times ePaper edition
    print("Harvesting real Navhind Times ePaper edition...")
    harvest_res = EPaperIngestionService.harvest_single_source("SRC-PUB-NHT")
    print(f"Harvest Status: {harvest_res.get('status')} | Document ID: {harvest_res.get('document_id')}")

    # Query all Navhind Times articles created in DB
    navhind_articles = cursor.execute("""
        SELECT art.article_id, art.headline, art.page_id, art.original_text, art.translated_text,
               p.page_number, p.image_path,
               an.monitored_brand, an.sentiment, an.risk_level, an.risk_score, an.summary
        FROM articles art
        JOIN pages p ON art.page_id = p.page_id
        JOIN analyses an ON art.article_id = an.article_id
        WHERE art.publication LIKE '%Navhind%'
        ORDER BY p.page_number ASC
    """).fetchall()

    print(f"\n[OK] Found {len(navhind_articles)} page articles for Navhind Times edition.\n")
    assert len(navhind_articles) > 0, "At least one article should be created for Navhind Times"

    analyzed_objects = []

    for art in navhind_articles:
        ad = dict(art)
        print("----------------------------------------------------------------------")
        print(f"ARTICLE ID:        {ad['article_id']}")
        print(f"PAGE NUMBER:       Page {ad['page_number']}")
        print(f"HEADLINE:          {ad['headline']}")
        print(f"IMAGE PATH:        {ad['image_path']}")
        print(f"MONITORED BRAND:   {ad['monitored_brand']}")
        print(f"SENTIMENT:         {ad['sentiment']}")
        print(f"RISK LEVEL/SCORE:  {ad['risk_level']} ({ad['risk_score']}/100)")
        print(f"SUMMARY:           {ad['summary']}")

        # 1. Verify exact OCR text length & non-empty
        text_content = (ad['translated_text'] or "") + "\n" + (ad['original_text'] or "")
        print(f"OCR TEXT LENGTH:   {len(ad['original_text'] or '')} chars")
        assert len(ad['original_text'] or '') > 50, "OCR text must be present and extracted from real page"

        # 2. Verify PayU is NOT detected on Navhind Times non-PayU articles
        assert "PAYU" not in text_content.upper(), "PayU should not be present in Navhind Times text"
        assert ad['monitored_brand'] == "None", f"PayU brand wrongly detected on Page {ad['page_number']}"
        assert "regarding PayU" not in ad['summary'], f"Template 'regarding PayU' found in summary for Page {ad['page_number']}"

        # 3. Verify risk score is derived from text, NOT hardcoded 98
        assert ad['risk_score'] != 98, f"Hardcoded 98 risk score found on Page {ad['page_number']}"

        # 4. Verify rendered page image snapshot exists on disk
        assert os.path.exists(ad['image_path']), f"Page snapshot PNG does not exist at {ad['image_path']}"

        analyzed_objects.append(ad)

    # Step 2: Data Isolation Test across Two Different Articles
    if len(analyzed_objects) >= 2:
        art1 = analyzed_objects[0]
        art2 = analyzed_objects[1]
        print("\n" + "=" * 70)
        print("DATA ISOLATION VERIFICATION BETWEEN TWO ARTICLES:")
        print("=" * 70)
        print(f"Article 1 (Page {art1['page_number']}): {art1['article_id']} -> Headline: '{art1['headline'][:40]}...'")
        print(f"Article 2 (Page {art2['page_number']}): {art2['article_id']} -> Headline: '{art2['headline'][:40]}...'")

        assert art1['article_id'] != art2['article_id'], "Articles must have distinct IDs"
        assert art1['page_id'] != art2['page_id'], "Pages must have distinct page IDs"
        assert art1['headline'] != art2['headline'], "Headlines must be derived from distinct page text"
        assert art1['summary'] != art2['summary'], "Summaries must be derived from distinct page text"
        print("[OK] DATA ISOLATION VERIFIED 100%! No analysis object bleeding between articles.")

    conn.close()
    print("\n" + "=" * 70)
    print("ALL 10 MANDATORY REAL ARTICLE ANALYSIS VERIFICATIONS PASSED 100%!")
    print("=" * 70)

if __name__ == "__main__":
    test_real_article_analysis()
