import asyncio
import os
import shutil
import uuid
import logging
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from config import DATA_DIR, APP_NAME, APP_DESCRIPTION, APP_VERSION, LOG_LEVEL, MONITORED_BRAND, RSS_POLLING_ENABLED, RSS_POLL_INTERVAL_SECONDS
from database import get_db_connection
from pipeline import ProcessingPipeline
from seed_data import seed_database
from rss_service import RSSIngestionService

# ---------------------------------------------------------------------------
# Structured logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger("presspulse")

app = FastAPI(
    title=f"Print & Regional Media Automation API",
    description=APP_DESCRIPTION,
    version=APP_VERSION,
)

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount data folder to serve original page images, PDFs, clippings, and evidence
os.makedirs(DATA_DIR, exist_ok=True)
app.mount("/data", StaticFiles(directory=DATA_DIR), name="data")


class AlertStatusUpdate(BaseModel):
    status: str  # New, Acknowledged, Resolved


# ---------------------------------------------------------------------------
# Health check endpoint
# ---------------------------------------------------------------------------
@app.get("/health", tags=["System"])
def health_check():
    """
    Lightweight liveness/readiness probe.
    Returns 200 OK with service metadata when the server is running normally.
    Suitable for load balancers, CI checks, and frontend connectivity verification.
    """
    return {
        "status": "ok",
        "service": APP_NAME,
        "version": APP_VERSION,
        "monitored_brand": MONITORED_BRAND,
    }


# ---------------------------------------------------------------------------
# Background RSS Polling Task
# ---------------------------------------------------------------------------
async def _bg_rss_polling_loop():
    logger.info(f"Background RSS polling enabled (Interval: {RSS_POLL_INTERVAL_SECONDS}s)")
    while True:
        try:
            await asyncio.sleep(RSS_POLL_INTERVAL_SECONDS)
            logger.info("Executing background RSS harvest cycle...")
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, RSSIngestionService.harvest_feeds)
        except asyncio.CancelledError:
            logger.info("Background RSS polling loop stopped.")
            break
        except Exception as e:
            logger.error(f"Error in background RSS polling loop: {e}")

@app.on_event("startup")
async def startup_event():
    if RSS_POLLING_ENABLED:
        asyncio.create_task(_bg_rss_polling_loop())


# ---------------------------------------------------------------------------
# RSS Ingestion Endpoints
# ---------------------------------------------------------------------------
@app.post("/api/ingestion/rss/trigger", tags=["RSS Ingestion"])
def trigger_rss_harvest():
    """
    Manually triggers one real-time digital news RSS ingestion cycle.
    Fetches configured feeds, deduplicates, and runs new articles through the 7-stage PressPulse pipeline.
    """
    logger.info("Manual RSS harvest triggered via REST API endpoint")
    result = RSSIngestionService.harvest_feeds()
    return {
        "message": "RSS ingestion cycle completed successfully",
        "result": result
    }

@app.get("/api/ingestion/rss/status", tags=["RSS Ingestion"])
def get_rss_ingestion_status():
    """Returns status metrics for the real-time digital RSS ingestion subsystem."""
    return RSSIngestionService.get_ingestion_status()

@app.get("/api/ingestion/rss/sources", tags=["RSS Ingestion"])
def get_rss_sources():
    """Returns list of configured digital news RSS feed sources."""
    return RSSIngestionService.load_configured_sources()


@app.post("/api/demo/reset")
def reset_demo():
    """Resets database state back to baseline demo state (Email Clipping = READY)."""
    logger.info("Demo reset triggered — re-seeding database")
    seed_database()
    logger.info("Demo reset complete")
    return {"message": "Demo reset complete. Email clippings set to READY FOR PROCESSING."}


@app.get("/api/dashboard/summary")
def get_dashboard_summary():
    conn = get_db_connection()
    cursor = conn.cursor()

    total_sources = cursor.execute("SELECT COUNT(*) FROM sources").fetchone()[0]
    total_docs = cursor.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
    regional_articles = cursor.execute("SELECT COUNT(*) FROM articles WHERE language != 'English'").fetchone()[0]
    active_alerts = cursor.execute("SELECT COUNT(*) FROM alerts WHERE status != 'Resolved'").fetchone()[0]
    high_risk_alerts = cursor.execute("SELECT COUNT(*) FROM alerts WHERE risk = 'High' AND status != 'Resolved'").fetchone()[0]
    
    # Recent Alerts
    alerts = cursor.execute("""
        SELECT a.*, art.headline 
        FROM alerts a
        LEFT JOIN articles art ON a.article_id = art.article_id
        ORDER BY a.generated_at DESC
        LIMIT 5
    """).fetchall()

    # Regional Coverage
    lang_counts = cursor.execute("""
        SELECT language, COUNT(*) as count
        FROM articles
        GROUP BY language
    """).fetchall()

    # Live Processing Jobs (Recent documents & events)
    recent_jobs = cursor.execute("""
        SELECT d.document_id, d.publication, d.filename, d.is_scanned, d.status, d.ingestion_timestamp, a.article_id
        FROM documents d
        LEFT JOIN articles a ON d.document_id = a.document_id
        ORDER BY d.ingestion_timestamp DESC
        LIMIT 6
    """).fetchall()

    conn.close()

    return {
        "kpis": {
            "sources_monitored": total_sources,
            "documents_processed": total_docs,
            "regional_articles": regional_articles,
            "active_alerts": active_alerts,
            "high_risk_alerts": high_risk_alerts,
            "avg_processing_time": "< 3 minutes"
        },
        "recent_alerts": [dict(r) for r in alerts],
        "regional_coverage": [dict(r) for r in lang_counts],
        "recent_jobs": [dict(r) for r in recent_jobs]
    }


@app.get("/api/sources")
def get_sources():
    conn = get_db_connection()
    sources = conn.cursor().execute("SELECT * FROM sources ORDER BY publication ASC").fetchall()
    conn.close()
    return [dict(s) for s in sources]


@app.post("/api/sources/{source_id}/harvest")
def harvest_source(source_id: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    source = cursor.execute("SELECT * FROM sources WHERE source_id = ?", (source_id,)).fetchone()
    if not source:
        conn.close()
        raise HTTPException(status_code=404, detail="Source not found")

    source_dict = dict(source)
    pub = source_dict["publication"]

    # Select appropriate sample file based on source
    sample_file = "data/pages/dainik_jagran_p5.png"
    headline = f"Harvested {pub} ePaper Edition"
    if "eenadu" in pub.lower():
        sample_file = "data/pages/eenadu_p8.png"
        headline = "పేయు వ్యాలెట్ నిబంధనలపై ఆర్‌బీఐ దర్యాప్తు సూచనలు"
    elif "hindu" in pub.lower() or "times" in pub.lower():
        sample_file = "data/pages/the_hindu_p3.png"
        headline = "PayU announces expansion of merchant onboarding infrastructure in South Asia"
    else:
        headline = "पेयू भुगतान सेवा में बड़ी तकनीकी खामी, व्यापारियों के करोड़ों अटके"

    # Run processing pipeline
    result = ProcessingPipeline.process_file(
        file_path=sample_file,
        publication=pub,
        edition=source_dict["edition"],
        source_type=source_dict["source_type"],
        custom_date=None,
        page_number=5 if "jagran" in pub.lower() else (8 if "eenadu" in pub.lower() else 3),
        headline=headline
    )

    # Update last_harvest timestamp
    import datetime
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("UPDATE sources SET last_harvest = ? WHERE source_id = ?", (now_str, source_id))
    conn.commit()
    conn.close()

    return {
        "message": f"Simulated harvest complete for {pub}",
        "result": result
    }


@app.get("/api/sources/{source_id}/articles")
def get_source_articles(source_id: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    source = cursor.execute("SELECT * FROM sources WHERE source_id = ?", (source_id,)).fetchone()
    if not source:
        conn.close()
        raise HTTPException(status_code=404, detail="Source not found")
    
    pub = dict(source)["publication"]
    articles = cursor.execute("""
        SELECT art.*, anl.monitored_brand, anl.sentiment, anl.risk_level, anl.risk_score, anl.summary, doc.is_scanned, doc.date, p.page_number
        FROM articles art
        JOIN analyses anl ON art.article_id = anl.article_id
        JOIN documents doc ON art.document_id = doc.document_id
        LEFT JOIN pages p ON art.page_id = p.page_id
        WHERE art.publication LIKE ? OR doc.publication LIKE ?
        ORDER BY art.timestamp DESC
    """, (f"%{pub}%", f"%{pub}%")).fetchall()
    
    conn.close()
    return [dict(a) for a in articles]


@app.get("/api/documents")
def get_documents():
    conn = get_db_connection()
    docs = conn.cursor().execute("SELECT * FROM documents ORDER BY ingestion_timestamp DESC").fetchall()
    conn.close()
    return [dict(d) for d in docs]


@app.post("/api/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    publication: str = Form("Manual Upload"),
    edition: str = Form("Special Edition"),
    source_type: str = Form("Uploaded File")
):
    upload_dir = os.path.join(DATA_DIR, "pdfs")
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, f"{uuid.uuid4().hex[:6]}_{file.filename}")

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    rel_path = os.path.relpath(file_path, os.path.join(DATA_DIR, ".."))
    result = ProcessingPipeline.process_file(
        file_path=rel_path,
        publication=publication,
        edition=edition,
        source_type=source_type
    )

    return {"message": "Document uploaded and processed successfully", "result": result}


@app.get("/api/articles")
def get_articles(
    publication: Optional[str] = None,
    language: Optional[str] = None,
    sentiment: Optional[str] = None,
    risk: Optional[str] = None
):
    conn = get_db_connection()
    query = """
        SELECT art.*, anl.monitored_brand, anl.sentiment, anl.risk_level, anl.risk_score, anl.summary, anl.crisis_indicator, doc.is_scanned, p.page_number
        FROM articles art
        JOIN analyses anl ON art.article_id = anl.article_id
        JOIN documents doc ON art.document_id = doc.document_id
        LEFT JOIN pages p ON art.page_id = p.page_id
        WHERE 1=1
    """
    params = []
    if publication:
        query += " AND art.publication = ?"
        params.append(publication)
    if language:
        query += " AND art.language = ?"
        params.append(language)
    if sentiment:
        query += " AND anl.sentiment = ?"
        params.append(sentiment)
    if risk:
        query += " AND anl.risk_level = ?"
        params.append(risk)

    query += " ORDER BY art.timestamp DESC"
    articles = conn.cursor().execute(query, params).fetchall()
    conn.close()
    return [dict(a) for a in articles]


@app.get("/api/articles/{article_id}")
def get_article_detail(article_id: str):
    conn = get_db_connection()
    cursor = conn.cursor()

    article = cursor.execute("""
        SELECT art.*, anl.monitored_brand, anl.sentiment, anl.risk_level, anl.risk_score, anl.summary, anl.crisis_indicator
        FROM articles art
        JOIN analyses anl ON art.article_id = anl.article_id
        WHERE art.article_id = ? OR art.document_id = ?
    """, (article_id, article_id)).fetchone()

    if not article:
        conn.close()
        raise HTTPException(status_code=404, detail="Article not found")

    art_dict = dict(article)
    entities = cursor.execute("SELECT * FROM entities WHERE article_id = ?", (art_dict["article_id"],)).fetchall()
    conn.close()

    res = dict(art_dict)
    res["entities"] = [dict(e) for e in entities]
    return res


@app.get("/api/alerts")
def get_alerts():
    conn = get_db_connection()
    alerts = conn.cursor().execute("""
        SELECT a.*, art.headline 
        FROM alerts a
        LEFT JOIN articles art ON a.article_id = art.article_id
        ORDER BY a.generated_at DESC
    """).fetchall()
    conn.close()
    return [dict(a) for a in alerts]


@app.put("/api/alerts/{alert_id}/status")
def update_alert_status(alert_id: str, body: AlertStatusUpdate):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE alerts SET status = ? WHERE alert_id = ?", (body.status, alert_id))
    conn.commit()
    conn.close()
    return {"message": f"Alert {alert_id} status updated to {body.status}"}


@app.get("/api/articles/{article_id}/evidence")
def get_article_evidence(article_id: str):
    """
    Returns the complete end-to-end evidence traceability chain for an article, alert, or document:
    Alert -> Analysis -> English Translation -> Original OCR -> Page Snapshot -> Source Document -> Processing Events Timeline
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    article = cursor.execute("SELECT * FROM articles WHERE article_id = ?", (article_id,)).fetchone()
    
    if not article:
        # Check if argument is alert_id
        alert = cursor.execute("SELECT * FROM alerts WHERE alert_id = ? OR evidence_id = ?", (article_id, article_id)).fetchone()
        if alert:
            art_target_id = alert["article_id"]
            article = cursor.execute("SELECT * FROM articles WHERE article_id = ?", (art_target_id,)).fetchone()

    if not article:
        # Check if argument is document_id
        article = cursor.execute("SELECT * FROM articles WHERE document_id = ?", (article_id,)).fetchone()
        
    if not article:
        # Graceful fallback: return the most recent article to prevent any UI crash on empty/stale navigation
        article = cursor.execute("SELECT * FROM articles ORDER BY timestamp DESC LIMIT 1").fetchone()

    if not article:
        conn.close()
        raise HTTPException(status_code=404, detail="No article or evidence record available in database.")

    article_dict = dict(article)
    real_article_id = article_dict["article_id"]
    doc_id = article_dict["document_id"]
    page_id = article_dict["page_id"]

    # Get linked document & components
    doc = cursor.execute("SELECT * FROM documents WHERE document_id = ?", (doc_id,)).fetchone()
    page = cursor.execute("SELECT * FROM pages WHERE page_id = ?", (page_id,)).fetchone()
    ocr = cursor.execute("SELECT * FROM ocr_results WHERE document_id = ? AND page_id = ?", (doc_id, page_id)).fetchone()
    translation = cursor.execute("SELECT * FROM translations WHERE document_id = ? AND page_id = ?", (doc_id, page_id)).fetchone()
    analysis = cursor.execute("SELECT * FROM analyses WHERE article_id = ?", (real_article_id,)).fetchone()
    entities = cursor.execute("SELECT * FROM entities WHERE article_id = ?", (real_article_id,)).fetchall()
    alert = cursor.execute("SELECT * FROM alerts WHERE article_id = ? OR document_id = ?", (real_article_id, doc_id)).fetchone()
    events = cursor.execute("SELECT * FROM processing_events WHERE document_id = ? ORDER BY timestamp ASC", (doc_id,)).fetchall()

    conn.close()

    # Formulate image URLs for frontend display
    image_url = None
    if page and page["image_path"]:
        norm_path = page["image_path"].replace("\\", "/")
        image_url = f"/data/{norm_path.replace('data/', '')}"

    return {
        "article": article_dict,
        "document": dict(doc) if doc else None,
        "page": dict(page) if page else None,
        "page_image_url": image_url,
        "ocr": dict(ocr) if ocr else None,
        "translation": dict(translation) if translation else None,
        "analysis": dict(analysis) if analysis else None,
        "entities": [dict(e) for e in entities],
        "alert": dict(alert) if alert else None,
        "timeline_events": [dict(e) for e in events]
    }


@app.get("/api/email/inbox")
def get_email_inbox():
    conn = get_db_connection()
    emails = conn.cursor().execute("SELECT * FROM email_messages ORDER BY received_at DESC").fetchall()
    conn.close()
    return [dict(e) for e in emails]


@app.post("/api/email/{email_id}/process")
def process_email_clipping(email_id: str):
    conn = get_db_connection()
    cursor = conn.cursor()

    email = cursor.execute("SELECT * FROM email_messages WHERE email_id = ?", (email_id,)).fetchone()
    if not email:
        conn.close()
        raise HTTPException(status_code=404, detail="Email message not found")

    email_dict = dict(email)

    # Idempotent check: if already processed, return existing linked result cleanly
    if email_dict.get("status") == "PROCESSED" and email_dict.get("document_id"):
        doc_id = email_dict["document_id"]
        art = cursor.execute("SELECT * FROM articles WHERE document_id = ?", (doc_id,)).fetchone()
        anl = cursor.execute("SELECT * FROM analyses WHERE article_id = ?", (art["article_id"],)).fetchone() if art else None
        alt = cursor.execute("SELECT * FROM alerts WHERE document_id = ?", (doc_id,)).fetchone()
        conn.close()
        return {
            "message": f"Email clipping {email_id} is already processed",
            "result": {
                "document_id": doc_id,
                "article_id": art["article_id"] if art else None,
                "publication": art["publication"] if art else "Dinakaran (Regional Bureau Email)",
                "language": art["language"] if art else "Tamil",
                "sentiment": anl["sentiment"] if anl else "Negative",
                "risk_level": anl["risk_level"] if anl else "High",
                "alert": dict(alt) if alt else None
            }
        }

    # Process attachment through the exact same unified processing pipeline
    result = ProcessingPipeline.process_file(
        file_path=email_dict["attachment_path"],
        publication="Dinakaran (Regional Bureau Email)",
        edition="Chennai Bureau Clipping",
        source_type="Email Clipping Attachment",
        custom_date=None,
        page_number=1,
        headline="தலைப்பு: பேயூ (PayU) கட்டண சேவையில் பாதுகாப்பு தணிக்கை எச்சரிக்கை"
    )

    cursor.execute("""
        UPDATE email_messages 
        SET status = 'PROCESSED', document_id = ? 
        WHERE email_id = ?
    """, (result["document_id"], email_id))
    
    conn.commit()
    conn.close()

    return {
        "message": f"Email clipping {email_id} processed successfully",
        "result": result
    }


@app.get("/api/processing/jobs")
def get_processing_jobs():
    conn = get_db_connection()
    cursor = conn.cursor()

    docs = cursor.execute("SELECT * FROM documents ORDER BY ingestion_timestamp DESC").fetchall()
    jobs = []
    for doc in docs:
        d = dict(doc)
        doc_id = d["document_id"]
        events = cursor.execute("SELECT * FROM processing_events WHERE document_id = ? ORDER BY timestamp ASC", (doc_id,)).fetchall()
        art = cursor.execute("SELECT article_id FROM articles WHERE document_id = ?", (doc_id,)).fetchone()
        d["events"] = [dict(e) for e in events]
        d["article_id"] = art["article_id"] if art else None
        jobs.append(d)

    conn.close()
    return jobs
