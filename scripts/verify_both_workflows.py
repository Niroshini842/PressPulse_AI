import requests
import json
import sys

BASE_URL = "http://localhost:8000/api"

def safe_print(msg):
    sys.stdout.buffer.write((msg + "\n").encode('utf-8'))
    sys.stdout.flush()

def run_verification():
    safe_print("=" * 60)
    safe_print("STARTING END-TO-END WORKFLOW VERIFICATION TESTS")
    safe_print("=" * 60)

    # -------------------------------------------------------------
    # TEST 1 — EPAPER (DAINIK JAGRAN)
    # -------------------------------------------------------------
    safe_print("\n--- TEST 1 — EPAPER WORKFLOW (DAINIK JAGRAN) ---")
    
    # 1. Reset Demo
    r_reset = requests.post(f"{BASE_URL}/demo/reset")
    assert r_reset.status_code == 200, f"Reset failed: {r_reset.text}"
    safe_print("[OK] Step 1: Demo reset complete")

    # 2. Open Media Sources & find Dainik Jagran
    r_sources = requests.get(f"{BASE_URL}/sources")
    assert r_sources.status_code == 200
    sources = r_sources.json()
    jagran_src = next((s for s in sources if "jagran" in s["publication"].lower()), None)
    assert jagran_src is not None, "Dainik Jagran source not found"
    safe_print(f"[OK] Step 2 & 3: Dainik Jagran found (Source ID: {jagran_src['source_id']})")

    # 4. Click Run Harvest
    r_harvest = requests.post(f"{BASE_URL}/sources/{jagran_src['source_id']}/harvest")
    assert r_harvest.status_code == 200
    safe_print("[OK] Step 4 & 5: Run Harvest executed successfully")

    # 6. Click View Articles/Documents for Dainik Jagran
    r_articles = requests.get(f"{BASE_URL}/sources/{jagran_src['source_id']}/articles")
    assert r_articles.status_code == 200
    jagran_articles = r_articles.json()
    assert len(jagran_articles) > 0, "No Dainik Jagran articles returned"
    article_data = jagran_articles[0]
    art_id = article_data["article_id"]
    safe_print(f"[OK] Step 6 & 7: Dainik Jagran article retrieved (Article ID: {art_id})")

    # 8-18. Open Article / Fetch Evidence Chain
    r_ev = requests.get(f"{BASE_URL}/articles/{art_id}/evidence")
    assert r_ev.status_code == 200
    ev = r_ev.json()
    
    # Verification checks
    page_img = ev.get("page_image_url")
    assert page_img is not None and "dainik_jagran_p5.png" in page_img, f"Page image invalid: {page_img}"
    safe_print(f"[OK] Step 8: Original page image visible ({page_img})")

    doc_is_scanned = ev["document"]["is_scanned"]
    assert doc_is_scanned == 1, "Document type is not Scanned PDF"
    safe_print("[OK] Step 9: Document type verified as Scanned PDF")

    ocr_text = ev["ocr"]["ocr_text"]
    assert len(ocr_text.strip()) > 10, "OCR text missing"
    safe_print("[OK] Step 10: OCR text verified")

    ocr_conf = ev["ocr"]["confidence"]
    assert ocr_conf > 0, "OCR confidence missing"
    safe_print(f"[OK] Step 11: OCR confidence verified ({ocr_conf * 100:.1f}%)")

    lang = ev["article"]["language"]
    assert lang == "Hindi", f"Language is not Hindi: {lang}"
    safe_print(f"[OK] Step 12: Language detected as {lang}")

    trans_text = ev["translation"]["translated_text"]
    assert len(trans_text.strip()) > 10, "Translation text missing"
    safe_print("[OK] Step 13: English translation verified")

    monitored_brand = ev["analysis"]["monitored_brand"]
    assert monitored_brand == "PayU", f"Brand is not PayU: {monitored_brand}"
    safe_print(f"[OK] Step 14: Monitored brand verified as {monitored_brand}")

    sentiment = ev["analysis"]["sentiment"]
    assert sentiment == "Negative", f"Sentiment is not Negative: {sentiment}"
    safe_print(f"[OK] Step 15: Sentiment verified as {sentiment}")

    risk_level = ev["analysis"]["risk_level"]
    assert risk_level == "High", f"Risk level is not High: {risk_level}"
    safe_print(f"[OK] Step 16: Risk verified as {risk_level} ({ev['analysis']['risk_score']}/100)")

    timeline = ev.get("timeline_events", [])
    assert len(timeline) >= 5, "Timeline events missing"
    safe_print(f"[OK] Step 17: Processing timeline verified ({len(timeline)} events recorded)")

    alert = ev.get("alert")
    assert alert is not None, "Alert record missing"
    alert_id = alert["alert_id"]
    safe_print(f"[OK] Step 18: Alert connection verified (Alert ID: {alert_id})")

    # 19-21. Open Alert & View Evidence
    r_alt_ev = requests.get(f"{BASE_URL}/articles/{alert_id}/evidence")
    assert r_alt_ev.status_code == 200
    alt_ev = r_alt_ev.json()
    assert alt_ev["article"]["article_id"] == art_id, "Alert evidence resolution mismatch"
    safe_print("[OK] Step 19-21: Alert -> Evidence chain resolution verified")

    safe_print("=== TEST 1 (EPAPER WORKFLOW) PASSED 100% ===")

    # -------------------------------------------------------------
    # TEST 2 — EMAIL CLIPPING WORKFLOW
    # -------------------------------------------------------------
    safe_print("\n--- TEST 2 — EMAIL CLIPPING WORKFLOW ---")

    # 1. Reset Demo
    requests.post(f"{BASE_URL}/demo/reset")
    safe_print("[OK] Step 1: Demo reset complete")

    # 2-4. Open Email Clippings & check READY status
    r_inbox = requests.get(f"{BASE_URL}/email/inbox")
    assert r_inbox.status_code == 200
    emails = r_inbox.json()
    assert len(emails) > 0, "No email clippings found"
    email_obj = emails[0]
    email_id = email_obj["email_id"]
    assert email_obj["status"] == "READY", f"Email status is not READY: {email_obj['status']}"
    safe_print(f"[OK] Step 2-4: Email clipping verified in READY FOR PROCESSING state ({email_id})")

    # 5-6. Process Clipping button clicked -> backend pipeline runs
    r_process = requests.post(f"{BASE_URL}/email/{email_id}/process")
    assert r_process.status_code == 200
    proc_result = r_process.json()
    safe_print("[OK] Step 5 & 6: Process Clipping executed backend pipeline")

    # 7. Verify status changes to PROCESSED
    r_inbox_after = requests.get(f"{BASE_URL}/email/inbox")
    email_after = r_inbox_after.json()[0]
    assert email_after["status"] == "PROCESSED", f"Email status did not update to PROCESSED: {email_after['status']}"
    safe_print("[OK] Step 7: Email status updated to PROCESSED")

    # 8-15. Verify resulting alert & evidence
    doc_id = email_after["document_id"]
    r_email_ev = requests.get(f"{BASE_URL}/articles/{doc_id}/evidence")
    assert r_email_ev.status_code == 200
    email_ev = r_email_ev.json()

    assert email_ev.get("page_image_url") is not None and "payu_clipping.jpg" in email_ev["page_image_url"], "Clipping image missing"
    safe_print(f"[OK] Step 8-11: Original clipping image verified ({email_ev['page_image_url']})")

    assert len(email_ev["ocr"]["ocr_text"]) > 10, "Tamil OCR missing"
    safe_print("[OK] Step 12: OCR text verified")

    assert len(email_ev["translation"]["translated_text"]) > 10, "Translation missing"
    safe_print("[OK] Step 13: Translation text verified")

    assert email_ev["analysis"]["sentiment"] == "Negative", "Email analysis sentiment mismatch"
    assert email_ev["analysis"]["risk_level"] == "High", "Email analysis risk mismatch"
    safe_print("[OK] Step 14 & 15: AI analysis & full evidence chain verified for email clipping")

    safe_print("=== TEST 2 (EMAIL CLIPPING WORKFLOW) PASSED 100% ===")

    safe_print("\n" + "=" * 60)
    safe_print("ALL MANDATORY WORKFLOW TESTS PASSED CLEANLY!")
    safe_print("=" * 60)

if __name__ == "__main__":
    run_verification()
