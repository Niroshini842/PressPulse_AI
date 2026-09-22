import asyncio
import os
import shutil
import uuid
import logging
import json
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Response, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from config import (
    DATA_DIR, APP_NAME, APP_DESCRIPTION, APP_VERSION, LOG_LEVEL, MONITORED_BRAND,
    RSS_POLLING_ENABLED, RSS_POLL_INTERVAL_SECONDS,
    EPAPER_POLLING_ENABLED, EPAPER_POLL_INTERVAL_SECONDS,
    EMAIL_MONITOR_ENABLED, EMAIL_POLL_INTERVAL_SECONDS
)
from database import get_db_connection
from pipeline import ProcessingPipeline
from seed_data import seed_database
from rss_service import RSSIngestionService
from email_service import EmailMonitorService
from epaper_service import EPaperIngestionService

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

# Enable CORS for React frontend (allowing credentials with explicit origins for browser compliance)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ],
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:[0-9]+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount data folder to serve original page images, PDFs, clippings, and evidence
os.makedirs(DATA_DIR, exist_ok=True)
app.mount("/data", StaticFiles(directory=DATA_DIR), name="data")


class AlertStatusUpdate(BaseModel):
    status: str  # New, Acknowledged, Resolved


class AddRSSSourceInput(BaseModel):
    publication: str
    language: str = "English"
    edition: str = "Custom Digital RSS"
    feed_url: str


class PublishDemoArticleInput(BaseModel):
    title: str
    content: str
    guid: Optional[str] = None
    published_at: Optional[str] = None
    publication: str = "DEMO RSS"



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


async def _bg_email_polling_loop():
    logger.info(f"Background Email Inbox polling enabled (Interval: {EMAIL_POLL_INTERVAL_SECONDS}s)")
    while True:
        try:
            await asyncio.sleep(EMAIL_POLL_INTERVAL_SECONDS)
            logger.info("Executing background Email Inbox poll...")
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, EmailMonitorService.poll_inbox)
        except asyncio.CancelledError:
            logger.info("Background Email polling loop stopped.")
            break
        except Exception as e:
            logger.error(f"Error in background Email polling loop: {e}")


async def _bg_epaper_polling_loop():
    logger.info(f"Background ePaper polling enabled (Interval: {EPAPER_POLL_INTERVAL_SECONDS}s)")
    while True:
        try:
            await asyncio.sleep(EPAPER_POLL_INTERVAL_SECONDS)
            logger.info("Executing background ePaper polling cycle...")
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, EPaperIngestionService.poll_epapers)
        except asyncio.CancelledError:
            logger.info("Background ePaper polling loop stopped.")
            break
        except Exception as e:
            logger.error(f"Error in background ePaper polling loop: {e}")


@app.on_event("startup")
async def startup_event():
    RSSIngestionService.load_configured_sources()
    if RSS_POLLING_ENABLED:
        asyncio.create_task(_bg_rss_polling_loop())
    if EPAPER_POLLING_ENABLED:
        asyncio.create_task(_bg_epaper_polling_loop())
    if EMAIL_MONITOR_ENABLED:
        asyncio.create_task(_bg_email_polling_loop())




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


@app.get("/api/realtime/events", tags=["System"])
async def realtime_events():
    """Streams processing and RSS events so clients update as soon as work lands."""
    async def event_stream():
        conn = get_db_connection()
        try:
            latest_event = conn.execute("SELECT timestamp, event_id FROM processing_events ORDER BY timestamp DESC, event_id DESC LIMIT 1").fetchone()
            latest_log = conn.execute("SELECT timestamp, log_id FROM rss_harvest_logs ORDER BY timestamp DESC, log_id DESC LIMIT 1").fetchone()
            last_event_timestamp = latest_event["timestamp"] if latest_event else ""
            last_event_id = latest_event["event_id"] if latest_event else ""
            last_log_timestamp = latest_log["timestamp"] if latest_log else ""
            last_log_id = latest_log["log_id"] if latest_log else ""
        finally:
            conn.close()

        yield "event: connected\ndata: {\"status\": \"connected\"}\n\n"
        while True:
            conn = get_db_connection()
            try:
                events = conn.execute(
                    "SELECT * FROM processing_events WHERE timestamp > ? OR (timestamp = ? AND event_id > ?) ORDER BY timestamp ASC, event_id ASC LIMIT 20",
                    (last_event_timestamp, last_event_timestamp, last_event_id)
                ).fetchall()
                logs = conn.execute(
                    "SELECT * FROM rss_harvest_logs WHERE timestamp > ? OR (timestamp = ? AND log_id > ?) ORDER BY timestamp ASC, log_id ASC LIMIT 5",
                    (last_log_timestamp, last_log_timestamp, last_log_id)
                ).fetchall()
            finally:
                conn.close()

            for row in events:
                payload = dict(row)
                last_event_timestamp = payload["timestamp"]
                last_event_id = payload["event_id"]
                yield f"event: processing\ndata: {json.dumps(payload)}\n\n"
            for row in logs:
                payload = dict(row)
                last_log_timestamp = payload["timestamp"]
                last_log_id = payload["log_id"]
                yield f"event: rss\ndata: {json.dumps(payload)}\n\n"

            if not events and not logs:
                yield ": heartbeat\n\n"
            await asyncio.sleep(2)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )

@app.get("/api/ingestion/rss/sources", tags=["RSS Ingestion"])
def get_rss_sources():
    """Returns list of configured digital news RSS feed sources."""
    return RSSIngestionService.load_configured_sources()


@app.post("/api/ingestion/rss/sources/add", tags=["RSS Ingestion"])
def add_rss_source(data: AddRSSSourceInput):
    """Adds a new custom live RSS news feed source."""
    if not data.publication or not data.feed_url:
        raise HTTPException(status_code=400, detail="Publication and Feed URL are required")
    src = RSSIngestionService.add_custom_source(
        publication=data.publication,
        language=data.language,
        edition=data.edition,
        feed_url=data.feed_url
    )
    return {
        "message": "Custom RSS source added successfully",
        "source": src
    }


@app.get("/api/ingestion/rss/live-feed", tags=["RSS Ingestion"])
def get_live_rss_feed(limit: int = 20):
    """Returns latest live harvested RSS feed articles."""
    return RSSIngestionService.get_live_feed_items(limit=limit)


# ---------------------------------------------------------------------------
# Automated ePaper Harvesting Endpoints
# ---------------------------------------------------------------------------
@app.get("/api/ingestion/epaper/status", tags=["ePaper Ingestion"])
def get_epaper_ingestion_status():
    """Returns runtime status and configuration of automated ePaper harvesting service."""
    return EPaperIngestionService.get_status()


@app.post("/api/ingestion/epaper/trigger", tags=["ePaper Ingestion"])
def trigger_epaper_poll():
    """Manually triggers an immediate ePaper polling cycle."""
    return EPaperIngestionService.poll_epapers(force=True)



# ---------------------------------------------------------------------------
# Controlled Demo RSS Feed Endpoints (Presentation & Verification Testing)
# ---------------------------------------------------------------------------
DEMO_RSS_FILE = os.path.join(DATA_DIR, "demo_rss_items.json")

def _load_demo_rss_items() -> list:
    if os.path.exists(DEMO_RSS_FILE):
        try:
            with open(DEMO_RSS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    initial_items = [
        {
            "guid": "DEMO-ITEM-001",
            "title": "PayU Demo News Alert: Regional Merchant Payment Infrastructure Upgrade",
            "content": "PayU has announced a major technical upgrade across regional payment gateways in India to optimize merchant payouts and compliance.",
            "publication": "DEMO RSS",
            "published_at": "Sat, 19 Sep 2026 12:00:00 GMT",
            "url": "http://127.0.0.1:8000/api/ingestion/rss/demo/article/DEMO-ITEM-001"
        }
    ]
    with open(DEMO_RSS_FILE, "w", encoding="utf-8") as f:
        json.dump(initial_items, f, indent=2)
    return initial_items

def _save_demo_rss_items(items: list):
    with open(DEMO_RSS_FILE, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2)


@app.get("/api/ingestion/rss/demo/feed.xml", tags=["Controlled Demo RSS"])
def get_demo_rss_feed():
    """
    Serves a valid RSS 2.0 XML feed for Controlled Demo RSS presentation testing.
    The RSS poller discovers entries from this feed just like real external feeds.
    """
    items = _load_demo_rss_items()
    xml_items = []
    for item in items:
        xml_items.append(f"""    <item>
      <title>{item.get('title', 'Demo RSS News Title')}</title>
      <description>{item.get('content', 'Demo RSS News Content')}</description>
      <link>{item.get('url', 'http://127.0.0.1:8000/api/ingestion/rss/demo/article/' + item.get('guid', 'DEMO'))}</link>
      <guid isPermaLink="false">{item.get('guid', 'DEMO-001')}</guid>
      <pubDate>{item.get('published_at', 'Sat, 19 Sep 2026 12:00:00 GMT')}</pubDate>
    </item>""")

    xml_content = f"""<?xml version="1.0" encoding="UTF-8" ?>
<rss version="2.0">
  <channel>
    <title>DEMO RSS — Controlled Demo Feed</title>
    <description>PressPulse AI Presentation Controlled Demo RSS Feed</description>
    <link>http://127.0.0.1:8000/api/ingestion/rss/demo/feed.xml</link>
    <lastBuildDate>{datetime.now().strftime("%a, %d %b %Y %H:%M:%S GMT")}</lastBuildDate>
{"".join(xml_items)}
  </channel>
</rss>"""
    return Response(content=xml_content, media_type="application/xml")


@app.post("/api/ingestion/rss/demo/publish", tags=["Controlled Demo RSS"])
def publish_demo_rss_article(data: PublishDemoArticleInput):
    """
    Publishes a new article into the Controlled Demo RSS feed.
    Does NOT directly write to articles DB; updates feed.xml so the RSS poller discovers it naturally.
    """
    if not data.title or not data.content:
        raise HTTPException(status_code=400, detail="Title and Content are required")

    guid = data.guid or f"DEMO-ITEM-{uuid.uuid4().hex[:6].upper()}"
    pub_date = data.published_at or datetime.now().strftime("%a, %d %b %Y %H:%M:%S GMT")
    new_item = {
        "guid": guid,
        "title": data.title.strip(),
        "content": data.content.strip(),
        "publication": data.publication.strip() or "DEMO RSS",
        "published_at": pub_date,
        "url": f"http://127.0.0.1:8000/api/ingestion/rss/demo/article/{guid}"
    }

    items = _load_demo_rss_items()
    # Update existing or prepend new
    updated = False
    for i, it in enumerate(items):
        if it.get("guid") == guid:
            items[i] = new_item
            updated = True
            break
    if not updated:
        items.insert(0, new_item)

    _save_demo_rss_items(items)

    logger.info(f"Published demo article to Controlled Demo RSS feed: '{data.title}' (GUID: {guid})")
    return {
        "message": "Demo article published successfully to Controlled Demo RSS feed (feed.xml updated)",
        "guid": guid,
        "feed_url": "http://127.0.0.1:8000/api/ingestion/rss/demo/feed.xml",
        "article": new_item
    }



@app.post("/api/demo/reset")
def reset_demo():
    """Resets database state back to baseline demo state (Email Clipping = READY)."""
    logger.info("Demo reset triggered — re-seeding database")
    seed_database()
    RSSIngestionService.load_configured_sources()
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
    conn.close()

    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    source_dict = dict(source)
    is_rss = source_dict.get("source_type") == "Digital RSS" or source_dict.get("feed_url")

    if is_rss:
        result = RSSIngestionService.harvest_feeds()
        return {
            "message": f"Real-time RSS harvest cycle triggered for {source_dict['publication']}",
            "result": result
        }
    else:
        result = EPaperIngestionService.harvest_single_source(source_id)
        return {
            "message": f"Real ePaper harvesting cycle complete for {source_dict['publication']}",
            "result": result
        }



@app.post("/api/sources/{source_id}/toggle")
def toggle_source(source_id: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    source = cursor.execute("SELECT * FROM sources WHERE source_id = ?", (source_id,)).fetchone()
    if not source:
        conn.close()
        raise HTTPException(status_code=404, detail="Source not found")

    current_enabled = dict(source).get("enabled", 1)
    new_enabled = 0 if current_enabled else 1
    new_status = "Active" if new_enabled else "Disabled"

    cursor.execute("UPDATE sources SET enabled = ?, status = ? WHERE source_id = ?", (new_enabled, new_status, source_id))
    conn.commit()
    conn.close()

    return {
        "message": f"Source {source_id} toggled successfully",
        "source_id": source_id,
        "enabled": new_enabled,
        "status": new_status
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
        article = cursor.execute("SELECT * FROM articles WHERE document_id = ? ORDER BY timestamp DESC LIMIT 1", (article_id,)).fetchone()

    if not article:
        conn.close()
        raise HTTPException(status_code=404, detail="No article or evidence record available in database.")

    article_dict = dict(article)
    real_article_id = article_dict["article_id"]
    doc_id = article_dict["document_id"]
    page_id = article_dict.get("page_id")

    # Get linked document & components with strict page-level isolation
    doc = cursor.execute("SELECT * FROM documents WHERE document_id = ?", (doc_id,)).fetchone()
    page = cursor.execute("SELECT * FROM pages WHERE page_id = ?", (page_id,)).fetchone() if page_id else None
    if not page:
        page = cursor.execute("SELECT * FROM pages WHERE document_id = ? ORDER BY page_number ASC LIMIT 1", (doc_id,)).fetchone()

    ocr = cursor.execute("SELECT * FROM ocr_results WHERE page_id = ?", (page_id,)).fetchone() if page_id else None
    if not ocr:
        ocr = cursor.execute("SELECT * FROM ocr_results WHERE document_id = ? ORDER BY page_number ASC LIMIT 1", (doc_id,)).fetchone()

    translation = cursor.execute("SELECT * FROM translations WHERE page_id = ?", (page_id,)).fetchone() if page_id else None
    if not translation:
        translation = cursor.execute("SELECT * FROM translations WHERE document_id = ? ORDER BY page_number ASC LIMIT 1", (doc_id,)).fetchone()

    analysis = cursor.execute("SELECT * FROM analyses WHERE article_id = ?", (real_article_id,)).fetchone()
    entities = cursor.execute("SELECT * FROM entities WHERE article_id = ?", (real_article_id,)).fetchall()
    alert = cursor.execute("SELECT * FROM alerts WHERE article_id = ? OR (document_id = ? AND article_id IS NULL)", (real_article_id, doc_id)).fetchone()
    events = cursor.execute("SELECT * FROM processing_events WHERE document_id = ? ORDER BY timestamp ASC", (doc_id,)).fetchall()

    conn.close()

    # Formulate image URLs for frontend display
    doc_dict = dict(doc) if doc else {}
    source_type = doc_dict.get("source_type", "")
    pub_name = (article_dict.get("publication") or doc_dict.get("publication") or "").lower()
    is_digital_rss = "rss" in source_type.lower() or "digital" in source_type.lower()

    image_url = None
    if not is_digital_rss:
        raw_path = page["image_path"] if page and page["image_path"] else ""
        norm_path = raw_path.replace("\\", "/")

        if "data/" in norm_path:
            idx = norm_path.find("data/")
            rel_file = norm_path[idx:]
        else:
            rel_file = f"data/{norm_path.lstrip('/')}"

        abs_file = os.path.abspath(os.path.join(DATA_DIR, "..", rel_file))
        if not (os.path.exists(abs_file) and os.path.isfile(abs_file)) and os.path.exists(raw_path):
            abs_file = os.path.abspath(raw_path)

        if os.path.exists(abs_file) and os.path.isfile(abs_file):
            norm_abs = abs_file.replace("\\", "/")
            if "/data/" in norm_abs:
                rel_url_part = norm_abs.split("/data/", 1)[1]
                image_url = f"/data/{rel_url_part}"
            else:
                image_url = f"/data/{os.path.basename(abs_file)}"
        else:
            logger.warning(f"Original ePaper page image file missing at {abs_file} (raw_path={raw_path})")
            image_url = None


    return {
        "article": article_dict,
        "document": doc_dict,
        "page": dict(page) if page else None,
        "page_image_url": image_url,
        "is_digital_source": is_digital_rss,
        "ocr": dict(ocr) if ocr else None,
        "translation": dict(translation) if translation else None,
        "analysis": dict(analysis) if analysis else None,
        "entities": [dict(e) for e in entities],
        "alert": dict(alert) if alert else None,
        "timeline_events": [dict(e) for e in events]
    }


@app.get("/api/email/monitor/status", tags=["Email Ingestion"])
def get_email_monitor_status():
    """Returns runtime status and configuration of the live email inbox monitoring service."""
    return EmailMonitorService.get_status()


@app.post("/api/email/monitor/poll", tags=["Email Ingestion"])
def poll_email_inbox():
    """Manually triggers an immediate IMAP inbox check for clipping emails."""
    return EmailMonitorService.poll_inbox()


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


@app.get("/api/epaper/search", tags=["ePaper Harvesting"])
def search_epapers(
    q: Optional[str] = Query(None, description="Search keyword or phrase"),
    publication: Optional[str] = Query(None, description="Filter by publication"),
    edition: Optional[str] = Query(None, description="Filter by edition"),
    language: Optional[str] = Query(None, description="Filter by language"),
    date: Optional[str] = Query(None, description="Filter by exact date YYYY-MM-DD"),
    date_from: Optional[str] = Query(None, description="Filter by start date"),
    date_to: Optional[str] = Query(None, description="Filter by end date"),
    risk_level: Optional[str] = Query(None, description="Filter by risk level (High, Medium, Low)")
):
    """
    Searches across actual harvested ePaper page OCR text, returning strict page-level matching results.
    Each result links directly to its publisher page number, rendered page snapshot image, and evidence chain.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    query_str = (q or "").strip()

    sql = """
        SELECT 
            p.page_id, p.document_id, p.page_number, p.image_path,
            d.publication, d.edition, d.date, d.filename, d.source_type,
            o.ocr_text, o.confidence as ocr_confidence,
            a.article_id, a.headline, a.language,
            an.sentiment, an.risk_level, an.risk_score, an.summary
        FROM pages p
        JOIN documents d ON p.document_id = d.document_id
        LEFT JOIN ocr_results o ON p.page_id = o.page_id
        LEFT JOIN articles a ON p.page_id = a.page_id
        LEFT JOIN analyses an ON a.article_id = an.article_id
        WHERE 1=1
    """
    params = []

    if query_str:
        sql += " AND (o.ocr_text LIKE ? OR a.headline LIKE ? OR a.translated_text LIKE ?)"
        match_pattern = f"%{query_str}%"
        params.extend([match_pattern, match_pattern, match_pattern])

    if publication:
        sql += " AND d.publication LIKE ?"
        params.append(f"%{publication}%")

    if edition:
        sql += " AND d.edition LIKE ?"
        params.append(f"%{edition}%")

    if language:
        sql += " AND a.language = ?"
        params.append(language)

    if date:
        sql += " AND d.date = ?"
        params.append(date)

    if date_from:
        sql += " AND d.date >= ?"
        params.append(date_from)

    if date_to:
        sql += " AND d.date <= ?"
        params.append(date_to)

    if risk_level:
        sql += " AND an.risk_level = ?"
        params.append(risk_level)

    sql += " ORDER BY d.date DESC, p.page_number ASC LIMIT 100"

    rows = cursor.execute(sql, params).fetchall()
    conn.close()

    results = []
    for r in rows:
        row_dict = dict(r)
        raw_ocr = row_dict.get("ocr_text") or ""
        
        snippet = ""
        if query_str and query_str.lower() in raw_ocr.lower():
            idx = raw_ocr.lower().find(query_str.lower())
            start = max(0, idx - 60)
            end = min(len(raw_ocr), idx + len(query_str) + 90)
            snippet = ("..." if start > 0 else "") + raw_ocr[start:end].replace("\n", " ").strip() + ("..." if end < len(raw_ocr) else "")
        else:
            snippet = raw_ocr[:180].replace("\n", " ").strip() + "..." if raw_ocr else "No OCR text extracted"

        raw_img_path = row_dict.get("image_path") or ""
        norm_path = raw_img_path.replace("\\", "/")
        image_url = None
        
        if norm_path:
            if "data/" in norm_path:
                rel_url = norm_path[norm_path.find("data/") + 5:]
                image_url = f"/data/{rel_url}"
            else:
                image_url = f"/data/pages/{os.path.basename(norm_path)}"

        results.append({
            "result_id": f"RES-{row_dict['page_id']}",
            "article_id": row_dict.get("article_id"),
            "document_id": row_dict["document_id"],
            "page_id": row_dict["page_id"],
            "publication": row_dict.get("publication"),
            "edition": row_dict.get("edition") or "Goa Edition",
            "issue_date": row_dict.get("date"),
            "publisher_page_number": row_dict["page_number"],
            "pdf_page_index": max(0, row_dict["page_number"] - 1),
            "headline": row_dict.get("headline") or f"{row_dict.get('publication')} Page {row_dict['page_number']}",
            "matched_snippet": snippet,
            "ocr_confidence": row_dict.get("ocr_confidence") or 0.99,
            "language": row_dict.get("language") or "English",
            "sentiment": row_dict.get("sentiment") or "Neutral",
            "risk_level": row_dict.get("risk_level") or "Low",
            "risk_score": row_dict.get("risk_score") or 0,
            "page_image_url": image_url
        })

    return {
        "status": "success",
        "query": query_str,
        "total_results": len(results),
        "results": results
    }

