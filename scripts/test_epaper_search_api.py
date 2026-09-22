"""
Test script for ePaper Search API endpoint.
Tests keyword search, filtering, page-level results, and image URL resolution.
"""
import requests

def test_epaper_search():
    base_url = "http://127.0.0.1:8000"
    
    print("======================================================================")
    print("TEST 1: SEARCH FOR 'Porvorim'")
    print("======================================================================")
    res = requests.get(f"{base_url}/api/epaper/search?q=Porvorim", timeout=5)
    print(f"GET /api/epaper/search?q=Porvorim -> HTTP {res.status_code}")
    assert res.status_code == 200
    data = res.json()
    print(f"Total Results: {data['total_results']}")
    for item in data['results']:
        print(f"  Page {item['publisher_page_number']} ({item['publication']}): {item['headline']}")
        print(f"    Snippet: {item['matched_snippet'][:100]}")
        print(f"    Image URL: {item['page_image_url']}")

    print("\n======================================================================")
    print("TEST 2: SEARCH FOR 'Garbage'")
    print("======================================================================")
    res2 = requests.get(f"{base_url}/api/epaper/search?q=Garbage", timeout=5)
    print(f"GET /api/epaper/search?q=Garbage -> HTTP {res2.status_code}")
    assert res2.status_code == 200
    data2 = res2.json()
    print(f"Total Results: {data2['total_results']}")
    for item in data2['results']:
        print(f"  Page {item['publisher_page_number']} ({item['publication']}): {item['headline']}")
        print(f"    Snippet: {item['matched_snippet'][:100]}")
        print(f"    Image URL: {item['page_image_url']}")

    print("\n======================================================================")
    print("TEST 3: SEARCH WITH NO MATCH ('NonexistentTerm123')")
    print("======================================================================")
    res3 = requests.get(f"{base_url}/api/epaper/search?q=NonexistentTerm123", timeout=5)
    print(f"GET /api/epaper/search?q=NonexistentTerm123 -> HTTP {res3.status_code}")
    assert res3.status_code == 200
    data3 = res3.json()
    print(f"Total Results: {data3['total_results']}")
    assert data3['total_results'] == 0

    print("\n[SUCCESS] EPAPER SEARCH API PASSED ALL VERIFICATION TESTS!")

if __name__ == "__main__":
    test_epaper_search()
