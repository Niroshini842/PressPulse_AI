"""
PressPulse AI — Live Continuous Email Inbox Monitoring Service
=============================================================
Provides background IMAP polling for incoming press bureau clipping emails.
Disabled by default unless EMAIL_MONITOR_ENABLED=true in backend/.env.
"""

import os
import imaplib
import email
from email.header import decode_header
import datetime
import uuid
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path

from config import (
    DATA_DIR,
    EMAIL_MONITOR_ENABLED,
    EMAIL_HOST,
    EMAIL_PORT,
    EMAIL_USERNAME,
    EMAIL_PASSWORD,
    EMAIL_USE_SSL,
    EMAIL_FOLDER,
    EMAIL_POLL_INTERVAL_SECONDS
)
from database import get_db_connection
from pipeline import ProcessingPipeline

logger = logging.getLogger("presspulse.email_service")


class EmailMonitorService:
    """IMAP client service for automated inbox polling and attachment processing."""

    _last_poll_timestamp: Optional[str] = None
    _last_error: Optional[str] = None
    _total_polled: int = 0
    _total_processed: int = 0

    @classmethod
    def get_status(cls) -> Dict[str, Any]:
        """Returns status and configuration details for the email monitoring service."""
        masked_username = ""
        if EMAIL_USERNAME:
            parts = EMAIL_USERNAME.split("@")
            if len(parts) == 2:
                masked_username = f"{parts[0][:2]}***@{parts[1]}"
            else:
                masked_username = f"{EMAIL_USERNAME[:2]}***"

        return {
            "enabled": EMAIL_MONITOR_ENABLED,
            "host": EMAIL_HOST,
            "port": EMAIL_PORT,
            "username": masked_username,
            "folder": EMAIL_FOLDER,
            "poll_interval_seconds": EMAIL_POLL_INTERVAL_SECONDS,
            "last_poll_timestamp": cls._last_poll_timestamp,
            "last_error": cls._last_error,
            "total_polled": cls._total_polled,
            "total_processed": cls._total_processed,
            "status": "Active" if (EMAIL_MONITOR_ENABLED and not cls._last_error) else ("Error" if cls._last_error else "Disabled"),
        }

    @classmethod
    def poll_inbox(cls) -> Dict[str, Any]:
        """
        Polls configured IMAP inbox for unread email messages with clipping attachments.
        Safe for background execution; catches exceptions cleanly.
        """
        if not EMAIL_MONITOR_ENABLED:
            return {"status": "disabled", "processed_count": 0}

        if not EMAIL_HOST or not EMAIL_USERNAME or not EMAIL_PASSWORD:
            cls._last_error = "IMAP credentials not configured in backend/.env"
            logger.warning("Email monitor enabled but IMAP credentials missing")
            return {"status": "unconfigured", "error": cls._last_error, "processed_count": 0}

        cls._last_poll_timestamp = datetime.datetime.now().isoformat()
        processed_count = 0
        mail = None

        try:
            # Connect to IMAP server
            if EMAIL_USE_SSL:
                mail = imaplib.IMAP4_SSL(EMAIL_HOST, EMAIL_PORT)
            else:
                mail = imaplib.IMAP4(EMAIL_HOST, EMAIL_PORT)

            mail.login(EMAIL_USERNAME, EMAIL_PASSWORD)
            mail.select(EMAIL_FOLDER)

            # Search for unseen messages
            status, messages = mail.search(None, 'UNSEEN')
            if status != 'OK':
                cls._last_error = f"IMAP search failed: {status}"
                return {"status": "error", "error": cls._last_error, "processed_count": 0}

            msg_ids = messages[0].split()
            cls._total_polled += len(msg_ids)

            clipping_dir = Path(DATA_DIR) / "clippings"
            clipping_dir.mkdir(parents=True, exist_ok=True)

            for msg_id in msg_ids:
                res, data = mail.fetch(msg_id, '(RFC822)')
                if res != 'OK':
                    continue

                raw_email = data[0][1]
                msg = email.message_from_bytes(raw_email)

                # Extract Subject & Sender
                subject = cls._decode_header_str(msg.get("Subject", "No Subject"))
                sender = cls._decode_header_str(msg.get("From", "Unknown Sender"))
                message_id = msg.get("Message-ID", str(uuid.uuid4()))

                # Process attachments
                for part in msg.walk():
                    if part.get_content_maintype() == 'multipart':
                        continue
                    if part.get('Content-Disposition') is None:
                        continue

                    filename = part.get_filename()
                    if not filename:
                        continue

                    filename = cls._decode_header_str(filename)
                    ext = Path(filename).suffix.lower()

                    if ext not in [".jpg", ".jpeg", ".png", ".pdf", ".webp", ".tiff"]:
                        continue

                    # Save attachment
                    safe_filename = f"email_{uuid.uuid4().hex[:8]}_{filename}"
                    save_path = clipping_dir / safe_filename

                    with open(save_path, "wb") as f:
                        f.write(part.get_payload(decode=True))

                    # Register and process email clipping
                    rec_id = f"EMAIL-{uuid.uuid4().hex[:8].upper()}"
                    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                    # Run unified pipeline
                    pipeline_res = ProcessingPipeline.process_file(
                        file_path=str(save_path),
                        publication="Live Regional Email Bureau",
                        edition="Monitored Inbox Feed",
                        source_type="Email Clipping Attachment",
                        custom_date=None,
                        page_number=1,
                        headline=f"{subject}"
                    )

                    doc_id = pipeline_res.get("document_id")

                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute("""
                        INSERT INTO email_messages (
                            email_id, sender, subject, received_at, attachment_name, attachment_path, status, document_id
                        ) VALUES (?, ?, ?, ?, ?, ?, 'PROCESSED', ?)
                    """, (
                        rec_id, sender, subject, now_str, filename, f"/data/clippings/{safe_filename}", doc_id
                    ))
                    conn.commit()
                    conn.close()

                    processed_count += 1
                    cls._total_processed += 1

            cls._last_error = None

        except Exception as e:
            err_msg = str(e)
            logger.error(f"Error during IMAP email inbox polling: {err_msg}")
            cls._last_error = err_msg
        finally:
            if mail:
                try:
                    mail.close()
                    mail.logout()
                except Exception:
                    pass

        return {
            "status": "success",
            "processed_count": processed_count,
            "last_poll": cls._last_poll_timestamp
        }

    @staticmethod
    def _decode_header_str(header_val: str) -> str:
        """Decodes MIME header strings into plain text UTF-8."""
        if not header_val:
            return ""
        decoded_list = decode_header(header_val)
        header_parts = []
        for content, encoding in decoded_list:
            if isinstance(content, bytes):
                try:
                    header_parts.append(content.decode(encoding or "utf-8", errors="replace"))
                except Exception:
                    header_parts.append(content.decode("utf-8", errors="replace"))
            else:
                header_parts.append(str(content))
        return " ".join(header_parts)
