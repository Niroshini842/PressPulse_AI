import sqlite3
import os

from config import DB_PATH  # noqa: E402 — centralised, env-overridable


def get_db_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=30.0)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Sources table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sources (
        source_id TEXT PRIMARY KEY,
        publication TEXT NOT NULL,
        language TEXT NOT NULL,
        edition TEXT NOT NULL,
        source_type TEXT NOT NULL,
        enabled INTEGER NOT NULL DEFAULT 1,
        authentication_required INTEGER NOT NULL DEFAULT 0,
        last_harvest TEXT,
        status TEXT NOT NULL DEFAULT 'Active'
    );
    """)

    # Ensure sources table has extended metadata columns
    existing_cols = [r["name"] for r in cursor.execute("PRAGMA table_info(sources)").fetchall()]
    new_cols = {
        "source_url": "TEXT",
        "last_checked": "TEXT",
        "last_successful_harvest": "TEXT",
        "last_issue_date": "TEXT",
        "last_artifact": "TEXT",
        "last_artifact_hash": "TEXT",
        "error": "TEXT"
    }
    for col_name, col_type in new_cols.items():
        if col_name not in existing_cols:
            cursor.execute(f"ALTER TABLE sources ADD COLUMN {col_name} {col_type}")


    # 2. Documents table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS documents (
        document_id TEXT PRIMARY KEY,
        publication TEXT NOT NULL,
        edition TEXT NOT NULL,
        date TEXT NOT NULL,
        source_type TEXT NOT NULL,
        filename TEXT NOT NULL,
        file_path TEXT NOT NULL,
        page_count INTEGER NOT NULL DEFAULT 1,
        is_scanned INTEGER NOT NULL DEFAULT 1,
        ingestion_timestamp TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Ingested'
    );
    """)

    # 3. Pages table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS pages (
        page_id TEXT PRIMARY KEY,
        document_id TEXT NOT NULL,
        page_number INTEGER NOT NULL,
        image_path TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Extracted',
        FOREIGN KEY(document_id) REFERENCES documents(document_id)
    );
    """)

    # 4. OCR Results table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ocr_results (
        ocr_id TEXT PRIMARY KEY,
        document_id TEXT NOT NULL,
        page_id TEXT NOT NULL,
        page_number INTEGER NOT NULL,
        ocr_text TEXT NOT NULL,
        confidence REAL NOT NULL,
        language_hint TEXT,
        provider TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        FOREIGN KEY(document_id) REFERENCES documents(document_id)
    );
    """)

    # 5. Translations table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS translations (
        translation_id TEXT PRIMARY KEY,
        document_id TEXT NOT NULL,
        page_id TEXT NOT NULL,
        source_language TEXT NOT NULL,
        original_text TEXT NOT NULL,
        translated_text TEXT NOT NULL,
        confidence REAL NOT NULL,
        preserved_entities TEXT NOT NULL,
        provider TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'COMPLETED',
        timestamp TEXT NOT NULL,
        FOREIGN KEY(document_id) REFERENCES documents(document_id)
    );
    """)

    # 6. Articles table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS articles (
        article_id TEXT PRIMARY KEY,
        document_id TEXT NOT NULL,
        page_id TEXT NOT NULL,
        publication TEXT NOT NULL,
        language TEXT NOT NULL,
        headline TEXT NOT NULL,
        original_text TEXT NOT NULL,
        translated_text TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        FOREIGN KEY(document_id) REFERENCES documents(document_id)
    );
    """)

    # 7. Entities table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS entities (
        entity_id TEXT PRIMARY KEY,
        article_id TEXT NOT NULL,
        entity_name TEXT NOT NULL,
        entity_type TEXT NOT NULL,
        confidence REAL NOT NULL,
        FOREIGN KEY(article_id) REFERENCES articles(article_id)
    );
    """)

    # 8. Analyses table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS analyses (
        analysis_id TEXT PRIMARY KEY,
        article_id TEXT NOT NULL,
        monitored_brand TEXT NOT NULL,
        sentiment TEXT NOT NULL,
        risk_level TEXT NOT NULL,
        risk_score INTEGER NOT NULL,
        summary TEXT NOT NULL,
        crisis_indicator INTEGER NOT NULL DEFAULT 0,
        timestamp TEXT NOT NULL,
        FOREIGN KEY(article_id) REFERENCES articles(article_id)
    );
    """)

    # 9. Alerts table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS alerts (
        alert_id TEXT PRIMARY KEY,
        article_id TEXT NOT NULL,
        document_id TEXT NOT NULL,
        brand TEXT NOT NULL,
        publication TEXT NOT NULL,
        page INTEGER NOT NULL,
        language TEXT NOT NULL,
        sentiment TEXT NOT NULL,
        risk TEXT NOT NULL,
        score INTEGER NOT NULL,
        generated_at TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'New',
        evidence_id TEXT NOT NULL,
        FOREIGN KEY(article_id) REFERENCES articles(article_id)
    );
    """)

    # 10. Email Messages table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS email_messages (
        email_id TEXT PRIMARY KEY,
        sender TEXT NOT NULL,
        subject TEXT NOT NULL,
        received_at TEXT NOT NULL,
        attachment_name TEXT NOT NULL,
        attachment_path TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'READY',
        document_id TEXT,
        FOREIGN KEY(document_id) REFERENCES documents(document_id)
    );
    """)

    # 11. Processing Events table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS processing_events (
        event_id TEXT PRIMARY KEY,
        document_id TEXT NOT NULL,
        stage TEXT NOT NULL,
        message TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        details TEXT
    );
    """)

    # 12. RSS Feed Items table (for deduplication and RSS source tracking)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS rss_feed_items (
        item_id TEXT PRIMARY KEY,
        source_id TEXT NOT NULL,
        title TEXT NOT NULL,
        url TEXT UNIQUE NOT NULL,
        content_hash TEXT UNIQUE NOT NULL,
        publication TEXT NOT NULL,
        published_at TEXT,
        author TEXT,
        summary_or_content TEXT,
        document_id TEXT,
        article_id TEXT,
        ingested_at TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'PROCESSED',
        FOREIGN KEY(document_id) REFERENCES documents(document_id),
        FOREIGN KEY(article_id) REFERENCES articles(article_id)
    );
    """)

    # 13. RSS Harvest Logs table (for tracking background and manual RSS runs)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS rss_harvest_logs (
        log_id TEXT PRIMARY KEY,
        timestamp TEXT NOT NULL,
        sources_checked INTEGER NOT NULL DEFAULT 0,
        new_articles_count INTEGER NOT NULL DEFAULT 0,
        duplicates_skipped INTEGER NOT NULL DEFAULT 0,
        failed_sources_count INTEGER NOT NULL DEFAULT 0,
        details TEXT
    );
    """)

    # Non-destructive column additions to existing tables if missing
    try:
        cursor.execute("ALTER TABLE sources ADD COLUMN feed_url TEXT;")
    except sqlite3.OperationalError:
        pass  # Column already exists

    try:
        cursor.execute("ALTER TABLE documents ADD COLUMN source_url TEXT;")
    except sqlite3.OperationalError:
        pass

    try:
        cursor.execute("ALTER TABLE articles ADD COLUMN source_url TEXT;")
    except sqlite3.OperationalError:
        pass

    conn.commit()
    conn.close()
    print("Database initialized successfully.")

if __name__ == "__main__":
    init_db()
