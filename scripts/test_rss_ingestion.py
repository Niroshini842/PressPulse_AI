import os
import sys
import json
import sqlite3
import urllib.request

# Add backend directory to python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from database import get_db_connection, init_db
from rss_service import RSSIngestionService
from pipeline import ProcessingPipeline

def run_rss_tests():
    print("=" * 60)
    print("STARTING REAL-TIME RSS INGESTION TEST SUITE")
    print("=" * 60)

    # Initialize DB
    init_db()

    # TEST 1: Source Configuration Loading
    print("\n--- TEST 1: RSS Source Configuration Loading ---")
    sources = RSSIngestionService.load_configured_sources()
    assert len(sources) > 0, "No RSS sources loaded"
    print(f"[OK] {len(sources)} RSS sources loaded successfully from rss_sources.json")
    for s in sources:
        print(f"     - {s['publication']} ({s['feed_url']})")

    # TEST 2: First Ingestion Cycle (Real Public RSS Feeds)
    print("\n--- TEST 2: Ingesting Real Digital News RSS Feeds ---")
    conn = get_db_connection()
    initial_rss_items = conn.cursor().execute("SELECT COUNT(*) FROM rss_feed_items").fetchone()[0]
    conn.close()

    first_run = RSSIngestionService.harvest_feeds(max_items_per_feed=5)
    print(f"[OK] Harvest 1 Complete:")
    print(f"     - Sources Checked: {first_run['sources_checked']}")
    print(f"     - New Articles Discovered: {first_run['new_articles_count']}")
    print(f"     - Duplicates Skipped: {first_run['duplicates_skipped']}")
    print(f"     - Failed Sources: {first_run['failed_sources_count']}")

    assert first_run["sources_checked"] > 0, "No sources checked"

    # Verify DB persistence
    conn = get_db_connection()
    cursor = conn.cursor()
    total_rss_docs = cursor.execute("SELECT COUNT(*) FROM documents WHERE source_type = 'Digital RSS Feed'").fetchone()[0]
    total_rss_items = cursor.execute("SELECT COUNT(*) FROM rss_feed_items").fetchone()[0]
    conn.close()

    added_items = total_rss_items - initial_rss_items
    assert total_rss_docs > 0, "No RSS documents found in DB"
    assert added_items == first_run["new_articles_count"], f"Mismatch in DB items added ({added_items} vs {first_run['new_articles_count']})"
    print(f"[OK] Database persistence verified: {total_rss_docs} total documents & {added_items} new RSS items stored in this run.")

    # TEST 3: Deduplication Test (Immediate Second Run)
    print("\n--- TEST 3: Deduplication Verification (Second Run) ---")
    second_run = RSSIngestionService.harvest_feeds(max_items_per_feed=5)
    print(f"[OK] Harvest 2 Complete:")
    print(f"     - New Articles Discovered: {second_run['new_articles_count']}")
    print(f"     - Duplicates Skipped: {second_run['duplicates_skipped']}")

    assert second_run["new_articles_count"] == 0, f"Expected 0 new articles on second run, got {second_run['new_articles_count']}"
    assert second_run["duplicates_skipped"] > 0, f"Expected duplicates skipped > 0, got {second_run['duplicates_skipped']}"
    print("[OK] Deduplication verified 100%! All repeat items skipped.")

    # TEST 4: Backend Restart & Persistence Verification
    print("\n--- TEST 4: Backend Restart & Persistence Test ---")
    init_db()  # Simulates backend startup
    third_run = RSSIngestionService.harvest_feeds(max_items_per_feed=5)
    assert third_run["new_articles_count"] == 0, "New articles added after restart for identical feeds"
    assert third_run["duplicates_skipped"] > 0, "Deduplication failed after DB reconnect/restart"
    print("[OK] Post-restart deduplication verified 100%!")

    # TEST 5: Graceful Error Isolation (Malformed Feed)
    print("\n--- TEST 5: Malformed & Invalid Feed Error Handling ---")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR REPLACE INTO sources (source_id, publication, language, edition, source_type, enabled, authentication_required, feed_url, status)
        VALUES ('SRC-INVALID', 'Broken Source', 'English', 'Test', 'Digital RSS', 1, 0, 'https://invalid-nonexistent-domain-presspulse.org/rss.xml', 'Active')
    """)
    conn.commit()
    conn.close()

    error_run = RSSIngestionService.harvest_feeds(max_items_per_feed=2)
    print(f"[OK] Error Isolation Run Complete:")
    print(f"     - Failed Sources: {error_run['failed_sources_count']}")
    assert error_run["failed_sources_count"] >= 1, "Failed source not caught"
    print("[OK] Error isolation verified! Invalid feed logged without crashing pipeline.")

    # Clean up broken source
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM sources WHERE source_id = 'SRC-INVALID'")
    conn.commit()
    conn.close()

    # TEST 6: Status API Endpoint Logic
    print("\n--- TEST 6: RSS Ingestion Status Report ---")
    status = RSSIngestionService.get_ingestion_status()
    print(f"[OK] Total RSS Articles in DB: {status['total_rss_articles']}")
    print(f"[OK] Active RSS Sources: {status['active_rss_sources']}")

    print("\n" + "=" * 60)
    print("ALL REAL-TIME RSS INGESTION TESTS PASSED 100%!")
    print("=" * 60)

if __name__ == "__main__":
    run_rss_tests()
