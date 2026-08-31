import os
import json
import logging
import hashlib
import uuid
from datetime import datetime
import urllib.request
import feedparser
from database import get_db_connection
from pipeline import ProcessingPipeline
from config import RSS_CONFIG_FILE

logger = logging.getLogger("presspulse.rss")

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

        # Sync sources into database sources table if missing
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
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
                        UPDATE sources SET feed_url = ?, enabled = ? WHERE source_id = ?
                    """, (feed_url, enabled, source_id))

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

        logger.info(f"RSS harvest complete. Sources checked: {sources_checked}, New: {new_articles_count}, Duplicates skipped: {duplicates_skipped}, Failed: {failed_sources_count}")

        return {
            "timestamp": now_str,
            "sources_checked": sources_checked,
            "new_articles_count": new_articles_count,
            "duplicates_skipped": duplicates_skipped,
            "failed_sources_count": failed_sources_count,
            "details": run_details
        }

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
