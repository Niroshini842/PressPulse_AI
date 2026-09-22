"""
Verify Live Evidence API endpoint and HTTP static image endpoint.
"""
import requests

def verify_live_api():
    base_url = "http://127.0.0.1:8000"
    article_id = "ART-7ED11A15"

    print("======================================================================")
    print(f"VERIFYING LIVE EVIDENCE API FOR ARTICLE: {article_id}")
    print("======================================================================")

    ev_url = f"{base_url}/api/articles/{article_id}/evidence"
    res = requests.get(ev_url, timeout=5)
    
    print(f"GET {ev_url} -> HTTP {res.status_code}")
    if res.status_code != 200:
        print(f"Error response: {res.text}")
        return False

    data = res.json()
    print("Response Data:")
    print(f"  Article ID:     {data['article']['article_id']}")
    print(f"  Headline:       {data['article']['headline']}")
    print(f"  Publication:    {data['article']['publication']}")
    print(f"  Document ID:    {data['document']['document_id']}")
    print(f"  Doc Filename:   {data['document']['filename']}")
    print(f"  Page ID:        {data['page']['page_id']}")
    print(f"  Publisher Page: {data['page']['page_number']}")
    print(f"  page_image_url: {data['page_image_url']}")

    if not data['page_image_url']:
        print("\n[FAIL] page_image_url is STILL None!")
        return False

    # Check HTTP GET on image URL
    full_img_url = f"{base_url}{data['page_image_url']}"
    print(f"\nTesting image HTTP endpoint: GET {full_img_url}...")
    img_res = requests.get(full_img_url, timeout=5)
    print(f"GET {full_img_url} -> HTTP {img_res.status_code}")
    print(f"  Content-Type: {img_res.headers.get('Content-Type')}")
    print(f"  Content-Length: {len(img_res.content)} bytes")

    if img_res.status_code == 200 and "image" in img_res.headers.get("Content-Type", "").lower() and len(img_res.content) > 10000:
        print("\n[SUCCESS] LIVE EVIDENCE API AND STATIC IMAGE ENDPOINT VERIFIED 100%!")
        return True
    else:
        print("\n[FAIL] Image endpoint returned invalid response!")
        return False

if __name__ == "__main__":
    verify_live_api()
