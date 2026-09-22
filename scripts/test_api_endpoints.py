import requests
import json

BASE_URL = "http://localhost:8000/api"

def test_api():
    print("Testing Backend API Endpoints...\n")

    # 1. Summary
    res = requests.get(f"{BASE_URL}/dashboard/summary")
    assert res.status_code == 200
    print("[OK] GET /api/dashboard/summary ->", res.json()["kpis"])

    # 2. Sources
    res = requests.get(f"{BASE_URL}/sources")
    assert res.status_code == 200
    sources = res.json()
    print(f"[OK] GET /api/sources -> {len(sources)} sources found")

    # 3. Trigger Harvest
    src_id = sources[0]["source_id"]
    res = requests.post(f"{BASE_URL}/sources/{src_id}/harvest")
    assert res.status_code == 200
    print(f"[OK] POST /api/sources/{src_id}/harvest ->", res.json()["message"])

    # 4. Documents
    res = requests.get(f"{BASE_URL}/documents")
    assert res.status_code == 200
    docs = res.json()
    print(f"[OK] GET /api/documents -> {len(docs)} documents recorded")

    # 5. Articles
    res = requests.get(f"{BASE_URL}/articles")
    assert res.status_code == 200
    articles = res.json()
    print(f"[OK] GET /api/articles -> {len(articles)} articles found")

    # 6. Alerts
    res = requests.get(f"{BASE_URL}/alerts")
    assert res.status_code == 200
    alerts = res.json()
    print(f"[OK] GET /api/alerts -> {len(alerts)} alerts generated")

    # 7. Update Alert Status
    if alerts:
        alt_id = alerts[0]["alert_id"]
        res = requests.put(f"{BASE_URL}/alerts/{alt_id}/status", json={"status": "Acknowledged"})
        assert res.status_code == 200
        print(f"[OK] PUT /api/alerts/{alt_id}/status -> Acknowledged")

    # 8. Complete Evidence Traceability Chain
    if articles:
        art_id = articles[0]["article_id"]
        res = requests.get(f"{BASE_URL}/articles/{art_id}/evidence")
        assert res.status_code == 200
        ev = res.json()
        print(f"[OK] GET /api/articles/{art_id}/evidence -> Complete chain verified! (Doc: {ev['document']['document_id']}, Image: {ev['page_image_url']})")

    # 9. Email Inbox
    res = requests.get(f"{BASE_URL}/email/inbox")
    assert res.status_code == 200
    emails = res.json()
    print(f"[OK] GET /api/email/inbox -> {len(emails)} email messages in bureau inbox")

    # 10. Process Email Clipping Attachment
    if emails:
        eml_id = emails[0]["email_id"]
        res = requests.post(f"{BASE_URL}/email/{eml_id}/process")
        assert res.status_code == 200
        print(f"[OK] POST /api/email/{eml_id}/process -> Attachment processed through AI pipeline!")

    # 11. ePaper Ingestion Status
    res = requests.get(f"{BASE_URL}/ingestion/epaper/status")
    assert res.status_code == 200
    epaper_st = res.json()
    print(f"[OK] GET /api/ingestion/epaper/status -> Monitored: {epaper_st['sources_monitored']}, Status: {epaper_st['status']}")

    # 12. ePaper Harvest Trigger
    res = requests.post(f"{BASE_URL}/ingestion/epaper/trigger")
    assert res.status_code == 200
    print(f"[OK] POST /api/ingestion/epaper/trigger -> {res.json()['status']}")

    # 13. Toggle Source
    res = requests.post(f"{BASE_URL}/sources/{src_id}/toggle")
    assert res.status_code == 200
    print(f"[OK] POST /api/sources/{src_id}/toggle -> Enabled: {res.json()['enabled']}")
    # Toggle back to original state
    requests.post(f"{BASE_URL}/sources/{src_id}/toggle")

    print("\nALL API ENDPOINTS TESTED AND VERIFIED SUCCESSFULLY!")

if __name__ == "__main__":

    test_api()
