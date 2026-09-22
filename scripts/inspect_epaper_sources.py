import requests
import hashlib
from typing import Dict, Any

SOURCES = [
    {
        "source_id": "SRC-HIN-01",
        "publication": "Dainik Jagran",
        "edition": "New Delhi Edition",
        "url": "https://epaper.jagran.com"
    },
    {
        "source_id": "SRC-HIN-02",
        "publication": "Dainik Bhaskar",
        "edition": "Bhopal Edition",
        "url": "https://epaper.bhaskar.com"
    },
    {
        "source_id": "SRC-TEL-01",
        "publication": "Eenadu",
        "edition": "Hyderabad Edition",
        "url": "https://epaper.eenadu.net"
    },
    {
        "source_id": "SRC-ENG-01",
        "publication": "The Hindu",
        "edition": "Chennai Edition",
        "url": "https://epaper.thehindu.com"
    },
    {
        "source_id": "SRC-ENG-02",
        "publication": "Times of India",
        "edition": "Mumbai Edition",
        "url": "https://epaper.timesofindia.com"
    }
]

def inspect_sources():
    print("=" * 70)
    print("INSPECTING REAL EPAPER PUBLISHER ENDPOINTS & ADAPTER DISCOVERY")
    print("=" * 70 + "\n")

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    for src in SOURCES:
        pub = src["publication"]
        url = src["url"]
        print(f"Checking {pub} ({src['edition']}) at {url}...")
        try:
            res = requests.get(url, headers=headers, timeout=10, allow_redirects=True)
            status_code = res.status_code
            content_type = res.headers.get("Content-Type", "")
            final_url = res.url
            content_length = len(res.content)
            is_html = "text/html" in content_type.lower()
            is_pdf_or_img = any(t in content_type.lower() for t in ["application/pdf", "image/png", "image/jpeg"])

            print(f"  -> HTTP Status: {status_code}")
            print(f"  -> Final URL: {final_url}")
            print(f"  -> Content-Type: {content_type}")
            print(f"  -> Content Length: {content_length} bytes")
            print(f"  -> Is Binary Artifact (PDF/Image): {is_pdf_or_img}")
            print(f"  -> Is HTML Page / Login Shell: {is_html}")

            if is_html:
                print(f"  -> RESULT: AUTHENTICATION REQUIRED / PAYWALL RESTRICTED (HTML landing page returned instead of raw PDF/Image artifact)")
            elif is_pdf_or_img:
                sha256 = hashlib.sha256(res.content).hexdigest()
                print(f"  -> RESULT: REAL ARTIFACT DISCOVERED! SHA-256: {sha256}")
            else:
                print(f"  -> RESULT: UNKNOWN CONTENT TYPE / UNAVAILABLE")

        except Exception as e:
            print(f"  -> ERROR: {e}")
            print(f"  -> RESULT: SOURCE UNAVAILABLE / FETCH ERROR")
        print("-" * 70)

if __name__ == "__main__":
    inspect_sources()
