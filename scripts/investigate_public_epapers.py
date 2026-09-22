import requests
import json
import re
from urllib.parse import urljoin

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
}

candidates = [
    {"name": "The Tribune", "url": "https://epaper.tribuneindia.com/"},
    {"name": "The Statesman", "url": "https://epaper.thestatesman.com/"},
    {"name": "Assam Tribune", "url": "https://epaper.assamtribune.com/"},
    {"name": "Free Press Journal", "url": "https://epaper.freepressjournal.in/"},
    {"name": "Deccan Herald", "url": "https://epaper.deccanherald.com/"},
    {"name": "Financial Express", "url": "https://epaper.financialexpress.com/"},
    {"name": "Indian Express", "url": "https://epaper.indianexpress.com/"},
    {"name": "Lokmat", "url": "https://epaper.lokmat.com/"},
    {"name": "Pudhari", "url": "https://epaper.pudhari.news/"},
    {"name": "Dinamalar", "url": "https://epaper.dinamalar.com/"},
    {"name": "Sakshi", "url": "https://epaper.sakshi.com/"},
    {"name": "Millennium Post", "url": "https://epaper.millenniumpost.in/"},
]

def investigate():
    print("=" * 70)
    print("SEARCHING FOR GENUINELY PUBLIC & AUTHORIZED INDIAN EPAPER ARTIFACTS")
    print("=" * 70 + "\n")

    for cand in candidates:
        name = cand["name"]
        url = cand["url"]
        print(f"Investigating {name} ({url})...")

        try:
            res = requests.get(url, headers=headers, timeout=10, allow_redirects=True)
            print(f"  -> Initial GET Status: {res.status_code}")
            print(f"  -> Final URL: {res.url}")
            print(f"  -> Content-Type: {res.headers.get('Content-Type', '')}")

            content_type = res.headers.get('Content-Type', '').lower()

            if "application/pdf" in content_type or "image/" in content_type:
                print(f"  -> SUCCESS! Direct binary artifact returned directly: {content_type}, Size: {len(res.content)} bytes")
                continue

            # If HTML, search for embedded PDF links, edition metadata, or image tiles
            html = res.text
            pdf_links = re.findall(r'https?://[^\s\'"]+\.pdf', html, re.IGNORECASE)
            img_links = re.findall(r'https?://[^\s\'"]+(?:page|edition|epaper)[^\s\'"]+\.(?:png|jpg|jpeg)', html, re.IGNORECASE)
            api_endpoints = re.findall(r'https?://[^\s\'"]+/api/[^\s\'"]+', html, re.IGNORECASE)

            print(f"  -> Direct PDF links in HTML: {len(pdf_links)} found")
            if pdf_links:
                for pdf_url in pdf_links[:3]:
                    print(f"     Testing PDF URL: {pdf_url}")
                    try:
                        pdf_res = requests.get(pdf_url, headers=headers, timeout=8)
                        pdf_ct = pdf_res.headers.get("Content-Type", "")
                        print(f"     -> Status: {pdf_res.status_code}, Content-Type: {pdf_ct}, Length: {len(pdf_res.content)}")
                    except Exception as pe:
                        print(f"     -> Error: {pe}")

            print(f"  -> Direct Page Image links in HTML: {len(img_links)} found")
            if img_links:
                for img_url in img_links[:3]:
                    print(f"     Testing Image URL: {img_url}")
                    try:
                        img_res = requests.get(img_url, headers=headers, timeout=8)
                        img_ct = img_res.headers.get("Content-Type", "")
                        print(f"     -> Status: {img_res.status_code}, Content-Type: {img_ct}, Length: {len(img_res.content)}")
                    except Exception as ie:
                        print(f"     -> Error: {ie}")

        except Exception as e:
            print(f"  -> Exception: {e}")

        print("-" * 70)

if __name__ == "__main__":
    investigate()
