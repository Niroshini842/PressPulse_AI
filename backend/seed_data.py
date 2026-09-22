import os
import sqlite3
from datetime import datetime
from database import get_db_connection, init_db
from pipeline import ProcessingPipeline

def seed_database():
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    # Clear existing data for fresh seed run
    tables = ["sources", "documents", "pages", "ocr_results", "translations", 
              "articles", "entities", "analyses", "alerts", "email_messages", "processing_events"]
    for t in tables:
        cursor.execute(f"DELETE FROM {t};")
    conn.commit()

    # 1. Seed ePaper Monitored Sources
    sources = [
        ("SRC-HIN-01", "Dainik Jagran", "Hindi", "New Delhi Edition", "ePaper PDF", 1, 1, "https://epaper.jagran.com", "2026-08-27 06:05:00", "AUTHENTICATION REQUIRED", "Publisher paywall access control (HTTP 403 / Login required)"),
        ("SRC-HIN-02", "Dainik Bhaskar", "Hindi", "Bhopal Edition", "ePaper PDF", 1, 1, "https://epaper.bhaskar.com", "2026-08-27 06:05:00", "AUTHENTICATION REQUIRED", "Publisher paywall access control (HTTP 403 / Login required)"),
        ("SRC-TEL-01", "Eenadu", "Telugu", "Hyderabad Edition", "ePaper PDF", 1, 1, "https://epaper.eenadu.net", "2026-08-27 06:05:00", "AUTHENTICATION REQUIRED", "Publisher paywall access control (HTTP 403 / Login required)"),
        ("SRC-ENG-01", "The Hindu", "English", "Chennai Edition", "ePaper PDF", 1, 1, "https://epaper.thehindu.com", "2026-08-27 06:05:00", "AUTHENTICATION REQUIRED", "Publisher subscriber auth required"),
        ("SRC-ENG-02", "Times of India", "English", "Mumbai Edition", "ePaper PDF", 1, 1, "https://epaper.timesofindia.com", "2026-08-27 06:05:00", "AUTHENTICATION REQUIRED", "Publisher subscriber auth required"),
        ("SRC-PUB-NHT", "Navhind Times", "English", "Goa Edition", "ePaper PDF", 1, 0, "https://epaper.navhindtimes.in/", "2026-09-21 06:00:00", "PUBLIC / ACTIVE", None),
    ]
    cursor.executemany("""
        INSERT INTO sources (source_id, publication, language, edition, source_type, enabled, authentication_required, source_url, last_harvest, status, error)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, sources)


    conn.commit()
    conn.close()

    print("Seeding baseline demo documents & running pipeline...")

    # 2. Process Demo Document 1: Dainik Jagran (Hindi)
    ProcessingPipeline.process_file(
        file_path="data/pages/dainik_jagran_p5.png",
        publication="Dainik Jagran",
        edition="New Delhi Edition",
        source_type="ePaper PDF",
        custom_date="2026-08-27",
        page_number=5,
        headline="पेयू भुगतान सेवा में बड़ी तकनीकी खामी, व्यापारियों के करोड़ों अटके"
    )

    # 3. Process Demo Document 2: Eenadu (Telugu)
    ProcessingPipeline.process_file(
        file_path="data/pages/eenadu_p8.png",
        publication="Eenadu",
        edition="Hyderabad Edition",
        source_type="ePaper PDF",
        custom_date="2026-08-27",
        page_number=8,
        headline="పేయు వ్యాలెట్ నిబంధనలపై ఆర్‌బీఐ దర్యాప్తు సూచనలు"
    )

    # 4. Process Demo Document 3: The Hindu (English)
    ProcessingPipeline.process_file(
        file_path="data/pages/the_hindu_p3.png",
        publication="The Hindu",
        edition="Chennai Edition",
        source_type="ePaper PDF",
        custom_date="2026-08-27",
        page_number=3,
        headline="PayU announces expansion of merchant onboarding infrastructure in South Asia"
    )

    # 5. Seed Email Bureau Inbox Item
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO email_messages (email_id, sender, subject, received_at, attachment_name, attachment_path, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        "EML-001",
        "bureau@chennai.com",
        "Today's clipping - PayU",
        "2026-08-27 06:01:00",
        "payu_clipping.jpg",
        "data/clippings/payu_clipping.jpg",
        "READY"
    ))
    conn.commit()
    conn.close()

    # 6. Harvest Navhind Times ePaper edition so ePaper articles exist immediately
    print("Harvesting public ePaper source (Navhind Times)...")
    try:
        from epaper_service import EPaperIngestionService
        EPaperIngestionService.harvest_single_source("SRC-PUB-NHT")
    except Exception as e:
        print(f"Initial ePaper harvest error: {e}")

    print("Database seeding completed successfully!")

if __name__ == "__main__":
    seed_database()
