import requests
import json
import re

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
}

target_urls = [
    # The Tribune
    "https://epaper.tribuneindia.com/",
    # The Pioneer
    "https://www.dailypioneer.com/epaper/",
    # The Statesman
    "https://epaper.thestatesman.com/",
    # Hans India
    "https://epaper.thehansindia.com/",
    # Hitavada
    "https://ehitavada.com/",
    # Free Press Journal
    "https://epaper.freepressjournal.in/",
    # Organiser
    "https://www.organiser.org/epaper/",
    # PIB (Press Information Bureau)
    "https://pib.gov.in/allRel.aspx",
    # Telangana Today
    "https://epaper.telanganatoday.com/",
    # Millennium Post
    "https://epaper.millenniumpost.in/"
]

def deep_inspect():
    print("=" * 70)
    print("DEEP NETWORK INSPECTION FOR OPEN EPAPER ENDPOINTS / APIS")
    print("=" * 70 + "\n")

    for url in target_urls:
        print(f"Inspecting {url}...")
        try:
            res = requests.get(url, headers=headers, timeout=10)
            print(f"  -> Status: {res.status_code}")
            html = res.text

            # Look for API urls, json endpoints, or image pattern matches
            api_matches = re.findall(r'https?://[^\s\'"]+/(?:api|edition|getpage|page|pdf|image)[^\s\'"]+', html, re.I)
            print(f"  -> API / Resource pattern matches: {len(api_matches)}")
            for match in api_matches[:5]:
                print(f"     * {match}")

            # Check for script sources
            script_srcs = re.findall(r'src=["\'](https?://[^\s\'"]+|\/[^\s\'"]+\.js)["\']', html, re.I)
            print(f"  -> Script tags: {len(script_srcs)}")
            for src in script_srcs[:3]:
                print(f"     - JS: {src}")

        except Exception as e:
            print(f"  -> Error: {e}")
        print("-" * 70)

if __name__ == "__main__":
    deep_inspect()
