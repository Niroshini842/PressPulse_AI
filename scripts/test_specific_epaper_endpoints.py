import requests

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
}

# Test known vendor API / page resource structures for Indian ePapers
urls_to_test = [
    # Hans India / Avahan platform
    "https://hicrst.avahan.net/Content/PageThumbSidebar279",
    "https://epaper.thehansindia.com/Home/GetPageImage",
    # Free Press Journal
    "https://epaper.freepressjournal.in/edition/page/1",
    # Hitavada
    "https://ehitavada.com/index.php",
    # The Tribune - check readwhere API or static assets
    "https://epaper.tribuneindia.com/c/74389201",
    "https://sf.readwhere.com/read/edition",
    # PIB Releases / PDF releases
    "https://static.pib.gov.in/WriteReadData/specificdocs/photo/2026/sep/ph_9780_20260902_18024501.png"
]

def test_endpoints():
    print("TESTING SPECIFIC EPAPER RESOURCE ENDPOINTS:")
    for url in urls_to_test:
        try:
            res = requests.get(url, headers=headers, timeout=8)
            ct = res.headers.get("Content-Type", "")
            print(f"URL: {url}")
            print(f"  Status: {res.status_code}, Content-Type: {ct}, Length: {len(res.content)}")
            is_bin = any(b in ct.lower() for b in ["image/", "application/pdf"])
            print(f"  Is Direct Binary Artifact: {is_bin}\n")
        except Exception as e:
            print(f"URL: {url} -> Exception: {e}\n")

if __name__ == "__main__":
    test_endpoints()
