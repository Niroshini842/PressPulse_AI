"""
PressPulse AI — Real ePaper Automated Ingestion & Polling Subsystem
====================================================================
Provides near-real-time automated polling, publisher edition resolution, actual artifact
content verification, SHA-256 deduplication, status tracking, and handoff to the
unified 7-stage PressPulse intelligence pipeline.
"""

import os
import re
import hashlib
import uuid
import logging
import datetime
import requests
from pathlib import Path
from typing import Dict, Any, List, Optional

from config import DATA_DIR, EPAPER_POLLING_ENABLED, EPAPER_POLL_INTERVAL_SECONDS
from database import get_db_connection
from pipeline import ProcessingPipeline

logger = logging.getLogger("presspulse.epaper")

# Known default publisher ePaper entry URLs
DEFAULT_EPAPER_URLS = {
    "SRC-HIN-01": "https://epaper.jagran.com",
    "SRC-HIN-02": "https://epaper.bhaskar.com",
    "SRC-TEL-01": "https://epaper.eenadu.net",
    "SRC-ENG-01": "https://epaper.thehindu.com",
    "SRC-ENG-02": "https://epaper.timesofindia.com",
    "SRC-PUB-NHT": "https://epaper.navhindtimes.in/"
}


class EPaperIngestionService:
    """Service handling real automated polling, edition resolution, artifact validation, and pipeline handoff."""

    _last_poll_timestamp: Optional[str] = None
    _next_poll_timestamp: Optional[str] = None
    _last_error: Optional[str] = None
    _is_polling: bool = False
    _total_polled: int = 0
    _downloads_completed: int = 0
    _new_editions_detected: int = 0
    _processing_count: int = 0

    @classmethod
    def get_status(cls) -> Dict[str, Any]:
        """Returns comprehensive status metrics for the ePaper harvesting subsystem."""
        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            # Query active ePaper sources (excluding Digital RSS)
            epaper_sources = cursor.execute("""
                SELECT source_id, publication, language, edition, source_type, enabled, authentication_required,
                       source_url, last_checked, last_successful_harvest, last_issue_date, last_artifact,
                       last_artifact_hash, last_harvest, status, error
                FROM sources
                WHERE source_type != 'Digital RSS'
                ORDER BY publication ASC
            """).fetchall()

            epaper_sources_list = [dict(s) for s in epaper_sources]
            total_monitored = len([s for s in epaper_sources_list if s.get("enabled", 1)])

            # Query real document stats for ePaper sources
            completed_docs = cursor.execute("""
                SELECT COUNT(*) FROM documents WHERE source_type NOT LIKE '%RSS%' AND source_type NOT LIKE '%Email%' AND status = 'Ingested'
            """).fetchone()[0]

            errors_count = 0
            for s in epaper_sources_list:
                st = (s.get("status") or "").upper()
                if any(err_st in st for err_st in ["ERROR", "FAILED", "AUTHENTICATION REQUIRED", "SOURCE UNAVAILABLE"]):
                    errors_count += 1

            # Calculate next poll timestamp if active
            next_poll = None
            if cls._last_poll_timestamp:
                try:
                    last_dt = datetime.datetime.fromisoformat(cls._last_poll_timestamp)
                    next_dt = last_dt + datetime.timedelta(seconds=EPAPER_POLL_INTERVAL_SECONDS)
                    next_poll = next_dt.isoformat()
                except Exception:
                    next_poll = None

            return {
                "polling_enabled": EPAPER_POLLING_ENABLED,
                "polling_interval_seconds": EPAPER_POLL_INTERVAL_SECONDS,
                "status": "Active" if EPAPER_POLLING_ENABLED else "Disabled",
                "is_polling": cls._is_polling,
                "last_poll_timestamp": cls._last_poll_timestamp,
                "next_poll_timestamp": next_poll or cls._next_poll_timestamp,
                "sources_monitored": total_monitored,
                "new_editions_detected": cls._new_editions_detected,
                "downloads_completed": cls._downloads_completed,
                "processing_count": completed_docs,
                "errors_count": errors_count,
                "last_error": cls._last_error,
                "sources": epaper_sources_list
            }
        finally:
            conn.close()

    @classmethod
    def compute_sha256(cls, file_bytes: bytes) -> str:
        """Computes deterministic SHA-256 fingerprint for downloaded artifact content."""
        sha256 = hashlib.sha256()
        sha256.update(file_bytes)
        return sha256.hexdigest()

    @classmethod
    def harvest_single_source(cls, source_id: str) -> Dict[str, Any]:
        """Harvests a single ePaper source using real network inspection logic."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            source = cursor.execute("SELECT * FROM sources WHERE source_id = ?", (source_id,)).fetchone()
            if not source:
                return {"status": "error", "message": f"Source {source_id} not found"}
            
            src_dict = dict(source)
            return cls._poll_individual_source(cursor, conn, src_dict)
        finally:
            conn.close()

    @classmethod
    def _poll_individual_source(cls, cursor, conn, src_dict: Dict[str, Any]) -> Dict[str, Any]:
        source_id = src_dict["source_id"]
        pub_name = src_dict["publication"]
        edition = src_dict["edition"]
        source_type = src_dict.get("source_type", "ePaper PDF")
        source_url = src_dict.get("source_url") or DEFAULT_EPAPER_URLS.get(source_id, f"https://epaper.{pub_name.lower().replace(' ', '')}.com")

        today_str = datetime.datetime.now().strftime("%Y-%m-%d")
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        logger.info(f"[EPAPER] Checking {pub_name} ({edition}) at {source_url}...")

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        }

        try:
            response = requests.get(source_url, headers=headers, timeout=12, allow_redirects=True)
            status_code = response.status_code
            content_type = response.headers.get("Content-Type", "").lower()
            content_bytes = response.content
            content_length = len(content_bytes)

            is_binary_artifact = any(ct in content_type for ct in ["application/pdf", "image/png", "image/jpeg", "image/jpg"])
            discovered_artifact_url = source_url

            # -----------------------------------------------------------------------
            # DISCOVERY: If homepage/portal returned HTML, inspect for direct PDF/Image edition resources
            # -----------------------------------------------------------------------
            if "text/html" in content_type:
                html_text = response.text
                pdf_matches = re.findall(r'href=["\'](https?://[^\s\'"]+/PageImages/pdf/[^\s\'"]+\.pdf)["\']', html_text, re.I)
                if not pdf_matches:
                    pdf_matches = re.findall(r'(https?://[^\s\'"]+/PageImages/pdf/[^\s\'"]+\.pdf)', html_text, re.I)
                if not pdf_matches:
                    pdf_matches = re.findall(r'href=["\'](https?://[^\s\'"]+\.pdf)["\']', html_text, re.I)

                # Exclude marketing / how-to PDFs
                pdf_matches = [p for p in pdf_matches if "subscribe" not in p.lower() and "how_to" not in p.lower()]

                if pdf_matches:
                    first_pdf_url = pdf_matches[0]
                    logger.info(f"[EPAPER] Discovered ePaper PDF resource for {pub_name}: {first_pdf_url}")

                    # Check if publisher uses per-page PDFs (e.g., ...-01.pdf, ...-02.pdf)
                    match_page_num = re.search(r"(-\d{2}\.pdf)$", first_pdf_url, re.I)
                    if match_page_num:
                        prefix = first_pdf_url[:match_page_num.start()]
                        logger.info(f"[EPAPER] Assembling multi-page edition from per-page PDFs: {prefix}-XX.pdf")
                        try:
                            import pymupdf
                            merged_doc = pymupdf.open()
                            pages_fetched = 0

                            for p_num in range(1, 30):
                                page_url = f"{prefix}-{p_num:02d}.pdf"
                                page_res = requests.get(page_url, headers=headers, timeout=10)
                                if page_res.status_code == 200 and len(page_res.content) > 1024 and b"%PDF" in page_res.content[:1024]:
                                    p_doc = pymupdf.open(stream=page_res.content, filetype="pdf")
                                    merged_doc.insert_pdf(p_doc)
                                    p_doc.close()
                                    pages_fetched += 1
                                else:
                                    break

                            if pages_fetched > 0:
                                content_bytes = merged_doc.tobytes()
                                content_length = len(content_bytes)
                                content_type = "application/pdf"
                                is_binary_artifact = True
                                status_code = 200
                                discovered_artifact_url = first_pdf_url
                                logger.info(f"[EPAPER] Successfully assembled {pages_fetched}-page complete edition for {pub_name} ({content_length} bytes)")
                            merged_doc.close()
                        except Exception as p_err:
                            logger.warning(f"[EPAPER] Failed to assemble multi-page edition: {p_err}. Falling back to single-page PDF.")

                    if not is_binary_artifact:
                        discovered_artifact_url = first_pdf_url
                        art_res = requests.get(discovered_artifact_url, headers=headers, timeout=15)
                        art_ct = art_res.headers.get("Content-Type", "").lower()

                        if any(ct in art_ct for ct in ["application/pdf", "image/png", "image/jpeg", "image/jpg"]) and len(art_res.content) > 1024:
                            content_type = art_ct
                            content_bytes = art_res.content
                            content_length = len(content_bytes)
                            is_binary_artifact = True
                            status_code = art_res.status_code

            # -----------------------------------------------------------------------
            # REQUIREMENT 1 & 5: Validate response is a real binary ePaper artifact, NOT HTML/Paywall/JS
            # -----------------------------------------------------------------------
            if not is_binary_artifact or content_length < 1024 or "text/html" in content_type:
                error_detail = (
                    f"Publisher paywall access control (HTTP {status_code} returned HTML landing page "
                    f"['{content_type}'] instead of raw ePaper PDF/Image artifact)"
                )
                logger.warning(f"[EPAPER] {pub_name} ({edition}): {error_detail}. No artifact downloaded.")

                cursor.execute("""
                    UPDATE sources 
                    SET last_checked = ?, status = 'AUTHENTICATION REQUIRED', authentication_required = 1, error = ?
                    WHERE source_id = ?
                """, (now_str, error_detail, source_id))
                conn.commit()

                return {
                    "source_id": source_id,
                    "publication": pub_name,
                    "edition": edition,
                    "discovered_url": discovered_artifact_url,
                    "http_status": status_code,
                    "content_type": content_type,
                    "downloaded": False,
                    "status": "AUTHENTICATION REQUIRED",
                    "error": error_detail,
                    "entered_pipeline": False
                }

            # -----------------------------------------------------------------------
            # REAL ARTIFACT DOWNLOADED: Save artifact, SHA-256 fingerprint & Deduplication
            # -----------------------------------------------------------------------
            sha256_hash = cls.compute_sha256(content_bytes)
            ext = ".pdf" if "pdf" in content_type else (".png" if "png" in content_type else ".jpg")
            artifact_filename = f"{source_id}_{today_str}_{sha256_hash[:8]}{ext}"

            epaper_dir = Path(DATA_DIR) / "epapers"
            epaper_dir.mkdir(parents=True, exist_ok=True)
            dest_artifact_path = epaper_dir / artifact_filename

            # Deduplication Check against DB documents & articles tables
            existing_doc = cursor.execute("""
                SELECT document_id FROM documents 
                WHERE (publication = ? AND date = ? AND source_type = ?) OR filename = ?
            """, (pub_name, today_str, source_type, artifact_filename)).fetchone()

            existing_art_count = 0
            if existing_doc:
                existing_art_count = cursor.execute("""
                    SELECT COUNT(*) FROM articles WHERE document_id = ?
                """, (existing_doc["document_id"],)).fetchone()[0]

            if existing_doc and existing_art_count > 0:
                logger.info(f"[EPAPER] {pub_name} ({today_str}): Edition already ingested with {existing_art_count} article(s) (SHA-256: {sha256_hash[:8]}).")
                cursor.execute("""
                    UPDATE sources SET last_checked = ?, last_harvest = ?, last_successful_harvest = ?, status = 'EDITION ACTIVE', error = NULL WHERE source_id = ?
                """, (now_str, now_str, now_str, source_id))
                conn.commit()

                return {
                    "source_id": source_id,
                    "publication": pub_name,
                    "edition": edition,
                    "discovered_url": discovered_artifact_url,
                    "http_status": status_code,
                    "content_type": content_type,
                    "artifact_path": str(dest_artifact_path),
                    "file_size": content_length,
                    "sha256": sha256_hash,
                    "downloaded": False,
                    "status": "EDITION ACTIVE",
                    "document_id": existing_doc["document_id"],
                    "entered_pipeline": False
                }

            # Save raw bytes to disk
            with open(dest_artifact_path, "wb") as f:
                f.write(content_bytes)

            cls._downloads_completed += 1
            cls._new_editions_detected += 1

            # Handoff to 7-stage PressPulse pipeline (without headline override so all pages process!)
            pipeline_res = ProcessingPipeline.process_file(
                file_path=str(dest_artifact_path),
                publication=pub_name,
                edition=edition,
                source_type=source_type,
                custom_date=today_str
            )

            current_status = "PUBLIC / ACTIVE" if "PUBLIC" in pub_name.upper() or source_id == "SRC-PUB-NHT" else "NEW EDITION DOWNLOADED"

            cursor.execute("""
                UPDATE sources 
                SET last_checked = ?, last_harvest = ?, last_successful_harvest = ?, last_issue_date = ?, 
                    last_artifact = ?, last_artifact_hash = ?, status = ?, error = NULL
                WHERE source_id = ?
            """, (now_str, now_str, now_str, today_str, str(dest_artifact_path), sha256_hash, current_status, source_id))
            conn.commit()

            logger.info(
                f"[NAVHIND HARVEST] source_id={source_id} edition={edition} issue_date={today_str} "
                f"discovery_status=SUCCESS download_status=COMPLETED file_size={content_length} "
                f"document_id={pipeline_res.get('document_id')}"
            )

            return {
                "source_id": source_id,
                "publication": pub_name,
                "edition": edition,
                "discovered_url": discovered_artifact_url,
                "http_status": status_code,
                "content_type": content_type,
                "artifact_path": str(dest_artifact_path),
                "file_size": content_length,
                "sha256": sha256_hash,
                "downloaded": True,
                "status": current_status,
                "document_id": pipeline_res.get("document_id"),
                "entered_pipeline": True
            }

        except Exception as e:
            err_msg = f"Network/Connection error fetching {source_url}: {str(e)}"
            logger.error(f"[EPAPER] {pub_name} ({edition}): {err_msg}")
            cursor.execute("""
                UPDATE sources SET last_checked = ?, status = 'FETCH ERROR', error = ? WHERE source_id = ?
            """, (now_str, err_msg, source_id))
            conn.commit()

            return {
                "source_id": source_id,
                "publication": pub_name,
                "edition": edition,
                "discovered_url": source_url,
                "downloaded": False,
                "status": "FETCH ERROR",
                "error": err_msg,
                "entered_pipeline": False
            }

    @classmethod
    def poll_epapers(cls, force: bool = False) -> Dict[str, Any]:
        """Executes one full automated ePaper polling, discovery, downloading, and pipeline handoff cycle."""
        if not EPAPER_POLLING_ENABLED and not force:
            return {"status": "disabled", "new_editions": 0, "processed": 0}

        cls._is_polling = True
        now_dt = datetime.datetime.now()
        cls._last_poll_timestamp = now_dt.isoformat()
        cls._next_poll_timestamp = (now_dt + datetime.timedelta(seconds=EPAPER_POLL_INTERVAL_SECONDS)).isoformat()
        cls._total_polled += 1

        logger.info("[EPAPER] ePaper polling cycle started...")

        conn = get_db_connection()
        cursor = conn.cursor()

        processed_results = []
        new_editions_count = 0
        failed_count = 0

        try:
            sources = cursor.execute("""
                SELECT * FROM sources WHERE source_type != 'Digital RSS' AND enabled = 1
            """).fetchall()

            for src in sources:
                src_dict = dict(src)
                res = cls._poll_individual_source(cursor, conn, src_dict)
                processed_results.append(res)
                if res.get("downloaded"):
                    new_editions_count += 1
                if any(st in res.get("status", "") for st in ["ERROR", "AUTHENTICATION REQUIRED", "FETCH ERROR"]):
                    failed_count += 1

            cls._last_error = f"{failed_count} ePaper source(s) restricted by publisher paywall / auth" if failed_count > 0 else None

        except Exception as e:
            cls._last_error = str(e)
            logger.error(f"[EPAPER] Error in ePaper polling loop: {e}")
        finally:
            conn.close()
            cls._is_polling = False

        logger.info(f"[EPAPER] ePaper polling cycle complete. Results: {len(processed_results)} sources checked.")

        return {
            "status": "success",
            "sources_polled": len(processed_results),
            "new_editions_detected": new_editions_count,
            "failed_sources": failed_count,
            "last_poll": cls._last_poll_timestamp,
            "results": processed_results
        }
