"""
Test backend connectivity via localhost vs 127.0.0.1.
"""
import requests

def test_connections():
    endpoints = [
        "http://127.0.0.1:8000/api/dashboard/summary",
        "http://localhost:8000/api/dashboard/summary",
        "http://127.0.0.1:8000/api/sources",
        "http://localhost:8000/api/sources",
        "http://127.0.0.1:8000/api/alerts",
        "http://localhost:8000/api/alerts",
        "http://127.0.0.1:8000/api/email/inbox",
        "http://localhost:8000/api/email/inbox",
        "http://127.0.0.1:8000/api/processing/jobs",
        "http://localhost:8000/api/processing/jobs",
    ]

    print("======================================================================")
    print("TESTING BACKEND CONNECTIVITY & ADDRESS RESOLUTION")
    print("======================================================================")

    for url in endpoints:
        try:
            res = requests.get(url, timeout=3)
            print(f"[OK] {url} -> HTTP {res.status_code}")
        except Exception as e:
            print(f"[FAIL] {url} -> Error: {e}")

if __name__ == "__main__":
    test_connections()
