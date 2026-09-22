import requests
import re

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
}

targets = [
    {"name": "Employment News (Govt of India)", "url": "https://employmentnews.gov.in/"},
    {"name": "E-Gazette (Govt of India)", "url": "https://egazette.gov.in/"},
    {"name": "Navhind Times (Goa)", "url": "https://epaper.navhindtimes.in/"},
    {"name": "State Times (Jammu)", "url": "http://epaper.statetimes.in/"},
    {"name": "The Morung Express (Nagaland)", "url": "https://morungexpress.com/epaper"},
    {"name": "Greater Kashmir", "url": "https://epaper.greaterkashmir.com/"},
    {"name": "Sikkim Express", "url": "https://epaper.sikkimexpress.com/"},
    {"name": "The Sangai Express (Manipur)", "url": "https://epaper.thesangaiexpress.com/"},
]

def test_more():
    print("=" * 70)
    print("INVESTIGATING ADDITIONAL REGIONAL & PUBLIC INDIAN EPAPERS")
    print("=" * 70 + "\n")

    for t in targets:
        name = t["name"]
        url = t["url"]
        print(f"Testing {name} ({url})...")
        try:
            res = requests.get(url, headers=headers, timeout=10, allow_redirects=True)
            print(f"  -> HTTP Status: {res.status_code}")
            print(f"  -> Final URL: {res.url}")
            print(f"  -> Content-Type: {res.headers.get('Content-Type', '')}")
            
            ct = res.headers.get('Content-Type', '').lower()
            if "application/pdf" in ct or "image/" in ct:
                print(f"  -> DIRECT BINARY ARTIFACT! Size: {len(res.content)} bytes")
            else:
                # Search for PDF links
                pdfs = re.findall(r'https?://[^\s\'"]+\.pdf', res.text, re.I)
                print(f"  -> Embedded PDF links found: {len(pdfs)}")
                for pdf_url in pdfs[:3]:
                    print(f"     Testing PDF URL: {pdf_url}")
                    try:
                        p_res = requests.get(pdf_url, headers=headers, timeout=8)
                        p_ct = p_res.headers.get("Content-Type", "")
                        print(f"     -> Status: {p_res.status_code}, Content-Type: {p_ct}, Length: {len(p_res.content)}")
                    except Exception as e:
                        print(f"     -> Error: {e}")
        except Exception as e:
            print(f"  -> Exception: {e}")
        print("-" * 70)

if __name__ == "__main__":
    test_more()
