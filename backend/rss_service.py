import os
import json
import logging
import hashlib
import uuid
import asyncio
from datetime import datetime
import urllib.request
import feedparser
from database import get_db_connection
from pipeline import ProcessingPipeline
from config import RSS_CONFIG_FILE

logger = logging.getLogger("presspulse.rss")

# SSE Subscriber Queues
_sse_subscribers = set()

def register_sse_subscriber(queue: asyncio.Queue):
    _sse_subscribers.add(queue)

def unregister_sse_subscriber(queue: asyncio.Queue):
    _sse_subscribers.discard(queue)

def broadcast_sse_event(event_type: str, data: dict):
    """Broadcasting events to all active SSE streaming clients."""
    payload = {
        "event": event_type,
        "data": data,
        "timestamp": datetime.now().isoformat()
    }
    for queue in list(_sse_subscribers):
        try:
            queue.put_nowait(payload)
        except Exception:
            pass


class RSSIngestionService:
    @staticmethod
    def load_configured_sources() -> list:
        """Loads RSS source definitions from configuration file and syncs them to DB."""
        if not os.path.exists(RSS_CONFIG_FILE):
            logger.warning(f"RSS configuration file not found at {RSS_CONFIG_FILE}")
            return []

        try:
            with open(RSS_CONFIG_FILE, "r", encoding="utf-8") as f:
                sources = json.load(f)
        except Exception as e:
            logger.error(f"Error reading RSS config file {RSS_CONFIG_FILE}: {e}")
            return []

        # Sync sources into database sources table
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # Explicitly delete retired RSS sources from DB
            retired_ids = ['SRC-RSS-FE-01', 'SRC-RSS-BBC-HIN', 'SRC-RSS-BBC-TEL', 'SRC-RSS-BBC-TAM', 'SRC-RSS-DEMO-01']
            placeholders = ",".join(["?"] * len(retired_ids))
            cursor.execute(f"DELETE FROM sources WHERE source_id IN ({placeholders})", retired_ids)

            for src in sources:
                source_id = src.get("source_id")
                publication = src.get("publication")
                language = src.get("language", "English")
                edition = src.get("edition", "Digital RSS")
                feed_url = src.get("feed_url")
                enabled = 1 if src.get("enabled", True) else 0

                existing = cursor.execute("SELECT source_id FROM sources WHERE source_id = ?", (source_id,)).fetchone()
                if not existing:
                    cursor.execute("""
                        INSERT INTO sources (source_id, publication, language, edition, source_type, enabled, authentication_required, feed_url, status)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (source_id, publication, language, edition, "Digital RSS", enabled, 0, feed_url, "Active"))
                else:
                    cursor.execute("""
                        UPDATE sources SET feed_url = ?, enabled = ?, language = ?, edition = ?, status = 'Active' WHERE source_id = ?
                    """, (feed_url, enabled, language, edition, source_id))

            conn.commit()

            db_sources = cursor.execute("""
                SELECT source_id, publication, language, edition, feed_url, enabled
                FROM sources
                WHERE source_type = 'Digital RSS' AND enabled = 1
            """).fetchall()

            return [dict(s) for s in db_sources]
        finally:
            conn.close()

    @staticmethod
    def add_custom_source(publication: str, language: str, edition: str, feed_url: str) -> dict:
        """Dynamically adds a custom live RSS news feed source to config and database."""
        source_id = f"SRC-RSS-CUST-{uuid.uuid4().hex[:6].upper()}"
        new_source = {
            "source_id": source_id,
            "publication": publication.strip(),
            "language": language.strip() or "English",
            "edition": edition.strip() or "Custom Digital RSS",
            "feed_url": feed_url.strip(),
            "enabled": True
        }

        sources = []
        if os.path.exists(RSS_CONFIG_FILE):
            try:
                with open(RSS_CONFIG_FILE, "r", encoding="utf-8") as f:
                    sources = json.load(f)
            except Exception:
                sources = []

        sources.append(new_source)
        with open(RSS_CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(sources, f, indent=2, ensure_ascii=False)

        # Sync with database
        RSSIngestionService.load_configured_sources()

        broadcast_sse_event("source_added", new_source)
        logger.info(f"Added custom live RSS source: {publication} ({feed_url})")
        return new_source

    @staticmethod
    def compute_content_hash(publication: str, title: str) -> str:
        """Generates a deterministic SHA-256 fingerprint for deduplication."""
        norm_pub = (publication or "").strip().lower()
        norm_title = (title or "").strip().lower()
        raw = f"{norm_pub}:{norm_title}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    @staticmethod
    def is_duplicate(cursor, url: str, content_hash: str) -> bool:
        """Checks if an article URL or title/content fingerprint hash already exists in DB."""
        if not url and not content_hash:
            return False

        # Check rss_feed_items table
        match = cursor.execute("""
            SELECT item_id FROM rss_feed_items WHERE url = ? OR content_hash = ?
        """, (url, content_hash)).fetchone()

        if match:
            return True

        # Fallback check documents / articles table for url
        doc_match = cursor.execute("""
            SELECT document_id FROM documents WHERE file_path = ? OR source_url = ?
        """, (url, url)).fetchone()

        return doc_match is not None

    @staticmethod
    def harvest_feeds(max_items_per_feed: int = 10) -> dict:
        """
        Executes one full ingestion cycle across all enabled RSS sources:
        Fetches feed (outside DB lock) -> parses entries -> deduplicates -> runs 7-stage pipeline -> stores traceability record.
        """
        sources = RSSIngestionService.load_configured_sources()
        now_str = datetime.now().isoformat()
        log_id = f"LOG-RSS-{uuid.uuid4().hex[:8].upper()}"

        sources_checked = 0
        new_articles_count = 0
        duplicates_skipped = 0
        failed_sources_count = 0
        run_details = []

        broadcast_sse_event("harvest_start", {"sources_count": len(sources), "timestamp": now_str})

        for src in sources:
            source_id = src["source_id"]
            publication = src["publication"]
            feed_url = src["feed_url"]
            edition = src.get("edition", "Digital RSS Feed")
            sources_checked += 1

            logger.info(f"Fetching RSS feed for {publication} ({feed_url})")

            # 1. Fetch feed over network (NO DB CONNECTION HELD DURING HTTP FETCH)
            feed_entries = []
            fetch_error = None
            try:
                req = urllib.request.Request(
                    feed_url,
                    headers={"User-Agent": "PressPulseAI-Bot/1.0 (Media Automation Engine)"}
                )
                with urllib.request.urlopen(req, timeout=10) as response:
                    xml_data = response.read()

                feed = feedparser.parse(xml_data)
                if feed.bozo and not feed.entries:
                    fetch_error = str(feed.bozo_exception or "Invalid feed XML structure")
                else:
                    feed_entries = feed.entries[:max_items_per_feed]
            except Exception as e:
                fetch_error = str(e)

            if fetch_error:
                logger.error(f"Error harvesting feed for {publication} ({feed_url}): {fetch_error}")
                failed_sources_count += 1
                run_details.append({
                    "publication": publication,
                    "status": "FAILED",
                    "error": fetch_error
                })
                continue

            # 2. Process fetched entries into DB
            src_new = 0
            src_dup = 0

            conn = get_db_connection()
            cursor = conn.cursor()

            try:
                for entry in feed_entries:
                    title = entry.get("title", "").strip()
                    link = entry.get("link", "").strip()
                    if not title or not link:
                        continue

                    author = entry.get("author", "") or entry.get("publisher", "")
                    published_at = entry.get("published", "") or entry.get("updated", "")
                    summary = entry.get("summary", "") or entry.get("description", "")

                    content_hash = RSSIngestionService.compute_content_hash(publication, title)

                    if RSSIngestionService.is_duplicate(cursor, link, content_hash):
                        duplicates_skipped += 1
                        src_dup += 1
                        continue

                    # Process new article through PressPulse pipeline
                    res = ProcessingPipeline.process_rss_article(
                        title=title,
                        content=summary,
                        url=link,
                        publication=publication,
                        source_id=source_id,
                        edition=edition,
                        published_at=published_at,
                        author=author,
                        conn=conn,
                        cursor=cursor
                    )

                    item_id = f"ITEM-RSS-{uuid.uuid4().hex[:8].upper()}"
                    cursor.execute("""
                        INSERT INTO rss_feed_items (item_id, source_id, title, url, content_hash, publication, published_at, author, summary_or_content, document_id, article_id, ingested_at, status)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        item_id, source_id, title, link, content_hash, publication,
                        published_at, author, summary[:500], res["document_id"],
                        res["article_id"], now_str, "PROCESSED"
                    ))

                    new_articles_count += 1
                    src_new += 1

                    # Broadcast new article event live to UI
                    broadcast_sse_event("new_article", {
                        "title": title,
                        "publication": publication,
                        "article_id": res["article_id"],
                        "document_id": res["document_id"],
                        "language": res.get("language", "English"),
                        "analysis": res.get("analysis", {}),
                        "alert": res.get("alert")
                    })

                # Update source last_harvest timestamp
                cursor.execute("UPDATE sources SET last_harvest = ? WHERE source_id = ?", (now_str, source_id))
                conn.commit()

                run_details.append({
                    "publication": publication,
                    "status": "SUCCESS",
                    "new_articles": src_new,
                    "duplicates_skipped": src_dup
                })

            finally:
                conn.close()

        # 3. Record harvest summary log
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO rss_harvest_logs (log_id, timestamp, sources_checked, new_articles_count, duplicates_skipped, failed_sources_count, details)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                log_id, now_str, sources_checked, new_articles_count,
                duplicates_skipped, failed_sources_count, json.dumps(run_details)
            ))
            conn.commit()
        finally:
            conn.close()

        harvest_result = {
            "timestamp": now_str,
            "sources_checked": sources_checked,
            "new_articles_count": new_articles_count,
            "duplicates_skipped": duplicates_skipped,
            "failed_sources_count": failed_sources_count,
            "details": run_details
        }

        broadcast_sse_event("harvest_complete", harvest_result)
        logger.info(f"RSS harvest complete. Sources checked: {sources_checked}, New: {new_articles_count}, Duplicates skipped: {duplicates_skipped}, Failed: {failed_sources_count}")

        return harvest_result

    @staticmethod
    def get_ingestion_status() -> dict:
        """Returns overview status of RSS ingestion subsystem."""
        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            last_log = cursor.execute("""
                SELECT * FROM rss_harvest_logs ORDER BY timestamp DESC LIMIT 1
            """).fetchone()

            total_rss_articles = cursor.execute("""
                SELECT COUNT(*) FROM rss_feed_items
            """).fetchone()[0]

            active_rss_sources = cursor.execute("""
                SELECT COUNT(*) FROM sources WHERE source_type = 'Digital RSS' AND enabled = 1
            """).fetchone()[0]

            recent_logs = cursor.execute("""
                SELECT * FROM rss_harvest_logs ORDER BY timestamp DESC LIMIT 5
            """).fetchall()

            last_log_dict = dict(last_log) if last_log else None
            if last_log_dict and last_log_dict.get("details"):
                try:
                    last_log_dict["details"] = json.loads(last_log_dict["details"])
                except Exception:
                    pass

            return {
                "polling_enabled": True,
                "total_rss_articles": total_rss_articles,
                "active_rss_sources": active_rss_sources,
                "last_harvest_log": last_log_dict,
                "recent_harvest_history": [dict(l) for l in recent_logs]
            }
        finally:
            conn.close()

    @staticmethod
    def get_live_feed_items(limit: int = 20) -> list:
        """Returns latest live harvested RSS feed articles with sentiment, risk & alerts."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            items = cursor.execute("""
                SELECT item.item_id, item.title, item.publication, item.url, item.ingested_at,
                       art.article_id, art.language, art.translated_text,
                       anl.monitored_brand, anl.sentiment, anl.risk_level, anl.risk_score, anl.summary,
                       alt.alert_id, alt.risk as alert_risk
                FROM rss_feed_items item
                LEFT JOIN articles art ON item.article_id = art.article_id
                LEFT JOIN analyses anl ON art.article_id = anl.article_id
                LEFT JOIN alerts alt ON art.article_id = alt.article_id
                ORDER BY item.ingested_at DESC
                LIMIT ?
            """, (limit,)).fetchall()

            return [dict(row) for row in items]
        finally:
            conn.close()
