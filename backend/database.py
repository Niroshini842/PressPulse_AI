import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "app.db")

def get_db_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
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

    conn.commit()
    conn.close()
    print("Database initialized successfully.")

if __name__ == "__main__":
    init_db()
