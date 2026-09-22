"""
PressPulse AI — Centralised Configuration
==========================================
All runtime settings are read from environment variables first.
If a variable is not set, the documented default is used.

To override, copy backend/.env.example to backend/.env and edit values.
The .env file is loaded automatically when the server starts (via python-dotenv).

IMPORTANT: Never commit .env or any file containing real secrets.
"""

import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Auto-load .env if present (requires python-dotenv; fails silently if absent)
# ---------------------------------------------------------------------------
try:
    from dotenv import load_dotenv

    _env_path = Path(__file__).parent / ".env"
    if _env_path.exists():
        load_dotenv(dotenv_path=_env_path)
except ImportError:
    pass  # python-dotenv not installed — all config falls back to env vars / defaults


def _get(key: str, default: str) -> str:
    """Read an environment variable with a fallback default."""
    return os.environ.get(key, default)


# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------
# Path is relative to the backend/ directory by default.
# Override with an absolute path if needed (e.g. in production).
_backend_dir = Path(__file__).parent
_default_db = str(_backend_dir / ".." / "data" / "app.db")
DB_PATH: str = _get("DB_PATH", _default_db)

# ---------------------------------------------------------------------------
# Data directory (served as static files for page images, PDFs, evidence)
# ---------------------------------------------------------------------------
_default_data = str(_backend_dir / ".." / "data")
DATA_DIR: str = _get("DATA_DIR", _default_data)

# ---------------------------------------------------------------------------
# Server
# ---------------------------------------------------------------------------
BACKEND_HOST: str = _get("BACKEND_HOST", "0.0.0.0")
BACKEND_PORT: int = int(_get("BACKEND_PORT", "8000"))

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
LOG_LEVEL: str = _get("LOG_LEVEL", "INFO").upper()

# ---------------------------------------------------------------------------
# Brand Monitoring
# ---------------------------------------------------------------------------
MONITORED_BRAND: str = _get("MONITORED_BRAND", "PayU")

# ---------------------------------------------------------------------------
# Real-Time RSS Ingestion Configuration
# ---------------------------------------------------------------------------
RSS_POLLING_ENABLED: bool = _get("RSS_POLLING_ENABLED", "true").lower() in ("true", "1", "yes")
RSS_POLL_INTERVAL_SECONDS: int = int(_get("RSS_POLL_INTERVAL_SECONDS", "300"))
RSS_CONFIG_FILE: str = _get("RSS_CONFIG_FILE", str(_backend_dir / "rss_sources.json"))

# ---------------------------------------------------------------------------
# ePaper Automated Ingestion & Polling Configuration
# ---------------------------------------------------------------------------
EPAPER_POLLING_ENABLED: bool = _get("EPAPER_POLLING_ENABLED", "true").lower() in ("true", "1", "yes")
EPAPER_POLL_INTERVAL_SECONDS: int = int(_get("EPAPER_POLL_INTERVAL_SECONDS", "300"))

# ---------------------------------------------------------------------------
# Email Bureau Monitoring Configuration
# ---------------------------------------------------------------------------
EMAIL_MONITOR_ENABLED: bool = _get("EMAIL_MONITOR_ENABLED", "false").lower() in ("true", "1", "yes")
EMAIL_HOST: str = _get("EMAIL_HOST", "imap.gmail.com")
EMAIL_PORT: int = int(_get("EMAIL_PORT", "993"))
EMAIL_USERNAME: str = _get("EMAIL_USERNAME", "")
EMAIL_PASSWORD: str = _get("EMAIL_PASSWORD", "")
EMAIL_USE_SSL: bool = _get("EMAIL_USE_SSL", "true").lower() in ("true", "1", "yes")
EMAIL_FOLDER: str = _get("EMAIL_FOLDER", "INBOX")
EMAIL_POLL_INTERVAL_SECONDS: int = int(_get("EMAIL_POLL_INTERVAL_SECONDS", "60"))

# ---------------------------------------------------------------------------
# Application metadata
# ---------------------------------------------------------------------------
APP_VERSION: str = "1.0.0"
APP_NAME: str = "PressPulse AI"
APP_DESCRIPTION: str = (
    "Print & Regional Media Automation — "
    "ePaper Ingestion, Regional OCR, Translation, Brand Analysis, Alerting, and Evidence Traceability."
)
