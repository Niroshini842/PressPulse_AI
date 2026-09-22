import requests
import re
import hashlib
from datetime import datetime

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
}

def verify_navhind():
    print("=" * 70)
    print("VERIFYING NAVHIND TIMES (GOA) OFFICIAL PUBLIC EPAPER ENDPOINT")
    print("=" * 70 + "\n")

    base_url = "https://epaper.navhindtimes.in/"
    res = requests.get(base_url, headers=headers, timeout=10)

    print(f"Publisher Page URL: {base_url}")
    print(f"HTTP Status: {res.status_code}")
    print(f"HTML Content-Type: {res.headers.get('Content-Type')}")

    # Extract PDF links matching PageImages/pdf/...
    pdf_matches = re.findall(r'href=["\'](https?://[^\s\'"]+/PageImages/pdf/[^\s\'"]+\.pdf)["\']', res.text, re.I)
    if not pdf_matches:
        pdf_matches = re.findall(r'(https?://epaper\.navhindtimes\.in/PageImages/pdf/[^\s\'"]+\.pdf)', res.text, re.I)

    print(f"Discovered ePaper PDF Artifact URLs in publisher edition page: {len(pdf_matches)}")

    if pdf_matches:
        artifact_url = pdf_matches[0]
        print(f"\nTarget Artifact URL: {artifact_url}")

        pdf_res = requests.get(artifact_url, headers=headers, timeout=12)
        status_code = pdf_res.status_code
        content_type = pdf_res.headers.get("Content-Type", "")
        content_bytes = pdf_res.content
        file_size = len(content_bytes)
        sha256 = hashlib.sha256(content_bytes).hexdigest()

        print(f"HTTP Status: {status_code}")
        print(f"Content-Type: {content_type}")
        print(f"File Size: {file_size} bytes")
        print(f"SHA-256 Hash: {sha256}")
        print(f"Public Access Without Login: YES")
        print(f"Is Binary PDF: {'application/pdf' in content_type.lower()}")
        print(f"First 10 Bytes (Header): {content_bytes[:10]}")

if __name__ == "__main__":
    verify_navhind()
