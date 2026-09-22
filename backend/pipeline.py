import os
import uuid
from datetime import datetime
from database import get_db_connection
from ingestion import IngestionService
from ocr_service import OCRService
from language_service import LanguageDetectionService
from translation_service import TranslationService
from analysis_service import AnalysisService
from alert_service import AlertService

class ProcessingPipeline:
    @staticmethod
    def process_file(
        file_path: str,
        publication: str,
        edition: str = "Main Edition",
        source_type: str = "ePaper PDF",
        custom_date: str = None,
        page_number: int = 1,
        headline: str = None
    ) -> dict:
        """
        Runs the complete end-to-end media automation pipeline:
        Ingest -> Detect PDF Type -> OCR -> Language Detect -> Translate -> Analyze -> Alert -> Traceability DB
        """
        conn = get_db_connection()
        cursor = conn.cursor()

        # Step 1: Ingestion
        ingest_data = IngestionService.inspect_and_ingest(
            file_path=file_path,
            publication=publication,
            edition=edition,
            source_type=source_type,
            custom_date=custom_date
        )
        doc_id = ingest_data["document_id"]
        now_str = datetime.now().isoformat()

        cursor.execute("""
            INSERT INTO documents (document_id, publication, edition, date, source_type, filename, file_path, page_count, is_scanned, ingestion_timestamp, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            doc_id, ingest_data["publication"], ingest_data["edition"], ingest_data["date"],
            ingest_data["source_type"], ingest_data["filename"], ingest_data["file_path"],
            ingest_data["page_count"], ingest_data["is_scanned"], ingest_data["ingestion_timestamp"], "Ingested"
        ))

        ProcessingPipeline._log_event(cursor, doc_id, "Ingest", f"Document ingested: {ingest_data['filename']} ({ingest_data['detection_label']})", now_str)

        # Determine which pages to process (process all pages if multi-page PDF and headline not forced)
        if headline or ingest_data["page_count"] == 1:
            pages_to_process = [page_number]
        else:
            pages_to_process = list(range(1, ingest_data["page_count"] + 1))

        first_art_id = None
        first_lang = None
        first_sentiment = None
        first_risk = None
        first_alert = None

        for p_num in pages_to_process:
            page_now_str = datetime.now().isoformat()

            # Step 2: Page Record & Snapshot Association
            page_id = f"PG-{uuid.uuid4().hex[:8].upper()}"
            image_path = file_path

            if file_path.lower().endswith('.pdf'):
                from config import DATA_DIR
                pages_dir = os.path.join(DATA_DIR, "pages")
                os.makedirs(pages_dir, exist_ok=True)
                rendered_image_name = f"{os.path.basename(file_path)}_p{p_num}.png"
                rendered_image_path = os.path.join(pages_dir, rendered_image_name)

                try:
                    import pymupdf
                    doc_pdf = pymupdf.open(file_path)
                    pdf_idx = max(0, min(p_num - 1, len(doc_pdf) - 1))
                    page_obj = doc_pdf[pdf_idx]
                    pix = page_obj.get_pixmap(dpi=150)
                    pix.save(rendered_image_path)
                    image_path = rendered_image_path
                    doc_pdf.close()
                except Exception as e:
                    image_path = f"data/pages/{os.path.basename(file_path)}.png"
            
            cursor.execute("""
                INSERT INTO pages (page_id, document_id, page_number, image_path, status)
                VALUES (?, ?, ?, ?, ?)
            """, (page_id, doc_id, p_num, image_path, "Extracted"))

            ProcessingPipeline._log_event(cursor, doc_id, "Page Extraction", f"Page {p_num} image snapshot prepared", page_now_str)

            # Step 3: OCR Engine
            if ingest_data["is_scanned"]:
                ocr_res = OCRService.process_image(image_path, p_num)
                ocr_text = ocr_res["ocr_text"]
                ocr_conf = ocr_res["confidence"]
                ocr_provider = ocr_res["provider"]
            else:
                page_text = ""
                if file_path.lower().endswith(".pdf"):
                    try:
                        import pymupdf
                        doc_pdf = pymupdf.open(file_path)
                        pdf_idx = max(0, min(p_num - 1, len(doc_pdf) - 1))
                        page_text = doc_pdf[pdf_idx].get_text().strip()
                        doc_pdf.close()
                    except Exception:
                        page_text = ""
                
                ocr_text = page_text if page_text else ingest_data.get("extracted_text_stream", "")
                ocr_conf = 0.99
                ocr_provider = "Direct Text Extraction (PDF Stream)"

            ocr_id = f"OCR-{uuid.uuid4().hex[:8].upper()}"
            cursor.execute("""
                INSERT INTO ocr_results (ocr_id, document_id, page_id, page_number, ocr_text, confidence, language_hint, provider, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (ocr_id, doc_id, page_id, p_num, ocr_text, ocr_conf, "", ocr_provider, page_now_str))

            ProcessingPipeline._log_event(cursor, doc_id, "OCR", f"Page {p_num} OCR completed ({ocr_conf*100:.1f}% confidence) via {ocr_provider}", page_now_str)

            # Step 4: Language Detection
            lang_res = LanguageDetectionService.detect_language(ocr_text)
            detected_lang = lang_res["language"]

            ProcessingPipeline._log_event(cursor, doc_id, "Language Detection", f"Page {p_num} language detected: {detected_lang} ({lang_res['confidence']*100:.1f}% confidence)", page_now_str)

            # Step 5: Translation Engine (Entity Preservation)
            trans_res = TranslationService.translate_to_english(ocr_text, detected_lang)
            translated_text = trans_res["translated_text"]
            trans_id = f"TR-{uuid.uuid4().hex[:8].upper()}"

            cursor.execute("""
                INSERT INTO translations (translation_id, document_id, page_id, source_language, original_text, translated_text, confidence, preserved_entities, provider, status, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                trans_id, doc_id, page_id, detected_lang, ocr_text, translated_text,
                trans_res["confidence"], ",".join(trans_res["preserved_entities"]),
                trans_res["provider"], trans_res["status"], page_now_str
            ))

            ProcessingPipeline._log_event(cursor, doc_id, "Translation", f"Page {p_num} translated to English (Status: {trans_res['status']})", page_now_str)

            # Step 6: Intelligence / Analysis
            analysis_res = AnalysisService.analyze_article(translated_text, ocr_text, publication, detected_lang)
            
            art_id = f"ART-{uuid.uuid4().hex[:8].upper()}"
            if first_art_id is None:
                first_art_id = art_id
                first_lang = detected_lang
                first_sentiment = analysis_res["sentiment"]
                first_risk = analysis_res["risk_level"]
            
            # Derive page-specific headline from OCR text
            lines = [l.strip() for l in ocr_text.split('\n') if l.strip()]
            headline_candidate = None
            for l in lines:
                l_clean = l.strip()
                if len(l_clean) > 15 and not any(skip in l_clean.lower() for skip in ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "september", "august", "page ", "rni no", "regd no", "local", "vol "]):
                    headline_candidate = l_clean
                    break

            art_headline = (headline if p_num == page_number and headline else None) or headline_candidate or (lines[0] if lines else f"{publication} Page {p_num}")
            
            cursor.execute("""
                INSERT INTO articles (article_id, document_id, page_id, publication, language, headline, original_text, translated_text, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (art_id, doc_id, page_id, publication, detected_lang, art_headline, ocr_text, translated_text, page_now_str))

            for entity in analysis_res["entities"]:
                ent_id = f"ENT-{uuid.uuid4().hex[:8].upper()}"
                cursor.execute("""
                    INSERT INTO entities (entity_id, article_id, entity_name, entity_type, confidence)
                    VALUES (?, ?, ?, ?, ?)
                """, (ent_id, art_id, entity["name"], entity["type"], entity["confidence"]))

            analysis_id = f"ANL-{uuid.uuid4().hex[:8].upper()}"
            cursor.execute("""
                INSERT INTO analyses (analysis_id, article_id, monitored_brand, sentiment, risk_level, risk_score, summary, crisis_indicator, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                analysis_id, art_id, analysis_res["monitored_brand"], analysis_res["sentiment"],
                analysis_res["risk_level"], analysis_res["risk_score"], analysis_res["summary"],
                1 if analysis_res["crisis_indicator"] else 0, page_now_str
            ))

            ProcessingPipeline._log_event(cursor, doc_id, "Analysis", f"Page {p_num} analysis completed: Brand {analysis_res['monitored_brand']}, Sentiment: {analysis_res['sentiment']}, Risk: {analysis_res['risk_level']} ({analysis_res['risk_score']}/100)", page_now_str)

            # Step 7: Alert Engine
            alert_data = None
            if AlertService.should_generate_alert(analysis_res):
                alert_obj = AlertService.create_alert(
                    article_data={
                        "article_id": art_id,
                        "document_id": doc_id,
                        "publication": publication,
                        "page_number": p_num,
                        "language": detected_lang
                    },
                    analysis=analysis_res
                )
                alert_data = alert_obj
                if first_alert is None:
                    first_alert = alert_obj

                cursor.execute("""
                    INSERT INTO alerts (alert_id, article_id, document_id, brand, publication, page, language, sentiment, risk, score, generated_at, status, evidence_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    alert_obj["alert_id"], alert_obj["article_id"], alert_obj["document_id"],
                    alert_obj["brand"], alert_obj["publication"], alert_obj["page"],
                    alert_obj["language"], alert_obj["sentiment"], alert_obj["risk"],
                    alert_obj["score"], alert_obj["generated_at"], alert_obj["status"],
                    alert_obj["evidence_id"]
                ))

                ProcessingPipeline._log_event(cursor, doc_id, "Alert Generation", f"HIGH PRIORITY ALERT GENERATED: {alert_obj['alert_id']} ({alert_obj['risk']} Risk)", page_now_str)

        cursor.execute("UPDATE documents SET status = 'Processed' WHERE document_id = ?", (doc_id,))
        conn.commit()
        conn.close()

        return {
            "document_id": doc_id,
            "article_id": first_art_id,
            "publication": publication,
            "language": first_lang,
            "sentiment": first_sentiment,
            "risk_level": first_risk,
            "alert": first_alert
        }

    @staticmethod
    def process_rss_article(
        title: str,
        content: str,
        url: str,
        publication: str,
        source_id: str = "SRC-RSS-GENERIC",
        edition: str = "Digital RSS Feed",
        published_at: str = None,
        author: str = None,
        conn = None,
        cursor = None
    ) -> dict:
        """
        Processes an incoming digital RSS article through the exact same 7-stage PressPulse pipeline:
        Ingest -> Text Extraction -> OCR Result (Direct Text Stream) -> Language Detect -> Translate -> Analyze -> Alert -> Traceability DB
        """
        should_close = False
        if conn is None or cursor is None:
            conn = get_db_connection()
            cursor = conn.cursor()
            should_close = True

        doc_id = f"DOC-RSS-{uuid.uuid4().hex[:8].upper()}"
        now_str = datetime.now().isoformat()
        date_str = datetime.now().strftime("%Y-%m-%d")

        clean_title = title.strip() if title else "RSS Digital News Article"
        full_text = f"{clean_title}\n\n{content.strip()}" if content else clean_title

        # Step 1: Ingestion Record
        cursor.execute("""
            INSERT INTO documents (document_id, publication, edition, date, source_type, filename, file_path, page_count, is_scanned, ingestion_timestamp, status, source_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            doc_id, publication, edition, date_str, "Digital RSS Feed",
            clean_title[:60], url, 1, 0, now_str, "Ingested", url
        ))

        ProcessingPipeline._log_event(cursor, doc_id, "Ingest", f"Digital RSS article ingested: {clean_title[:50]}... ({url})", now_str)

        # Step 2: Virtual Page Record
        page_id = f"PG-{uuid.uuid4().hex[:8].upper()}"
        image_path = "data/pages/rss_default.png"

        cursor.execute("""
            INSERT INTO pages (page_id, document_id, page_number, image_path, status)
            VALUES (?, ?, ?, ?, ?)
        """, (page_id, doc_id, 1, image_path, "Extracted"))

        ProcessingPipeline._log_event(cursor, doc_id, "Page Extraction", "Digital RSS content page registered", now_str)

        # Step 3: Direct Text Stream OCR Record
        ocr_id = f"OCR-{uuid.uuid4().hex[:8].upper()}"
        cursor.execute("""
            INSERT INTO ocr_results (ocr_id, document_id, page_id, page_number, ocr_text, confidence, language_hint, provider, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (ocr_id, doc_id, page_id, 1, full_text, 0.99, "", "Direct Digital Stream (RSS Parser)", now_str))

        ProcessingPipeline._log_event(cursor, doc_id, "OCR", "Digital text stream extracted directly from RSS feed", now_str)

        # Step 4: Language Detection
        lang_res = LanguageDetectionService.detect_language(full_text)
        detected_lang = lang_res["language"]

        ProcessingPipeline._log_event(cursor, doc_id, "Language Detection", f"Language detected: {detected_lang} ({lang_res['confidence']*100:.1f}% confidence)", now_str)

        # Step 5: Translation Engine (Entity Preservation)
        trans_res = TranslationService.translate_to_english(full_text, detected_lang)
        translated_text = trans_res["translated_text"]
        trans_id = f"TR-{uuid.uuid4().hex[:8].upper()}"

        cursor.execute("""
            INSERT INTO translations (translation_id, document_id, page_id, source_language, original_text, translated_text, confidence, preserved_entities, provider, status, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            trans_id, doc_id, page_id, detected_lang, full_text, translated_text,
            trans_res["confidence"], ",".join(trans_res["preserved_entities"]),
            trans_res["provider"], trans_res["status"], now_str
        ))

        ProcessingPipeline._log_event(cursor, doc_id, "Translation", f"Translated to English (Status: {trans_res['status']}, Entities: {', '.join(trans_res['preserved_entities'])})", now_str)

        # Step 6: Intelligence / Analysis
        analysis_res = AnalysisService.analyze_article(translated_text, full_text, publication, detected_lang)

        art_id = f"ART-RSS-{uuid.uuid4().hex[:8].upper()}"
        cursor.execute("""
            INSERT INTO articles (article_id, document_id, page_id, publication, language, headline, original_text, translated_text, timestamp, source_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (art_id, doc_id, page_id, publication, detected_lang, clean_title, full_text, translated_text, now_str, url))

        for entity in analysis_res["entities"]:
            ent_id = f"ENT-{uuid.uuid4().hex[:8].upper()}"
            cursor.execute("""
                INSERT INTO entities (entity_id, article_id, entity_name, entity_type, confidence)
                VALUES (?, ?, ?, ?, ?)
            """, (ent_id, art_id, entity["name"], entity["type"], entity["confidence"]))

        analysis_id = f"ANL-{uuid.uuid4().hex[:8].upper()}"
        cursor.execute("""
            INSERT INTO analyses (analysis_id, article_id, monitored_brand, sentiment, risk_level, risk_score, summary, crisis_indicator, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            analysis_id, art_id, analysis_res["monitored_brand"], analysis_res["sentiment"],
            analysis_res["risk_level"], analysis_res["risk_score"], analysis_res["summary"],
            1 if analysis_res["crisis_indicator"] else 0, now_str
        ))

        ProcessingPipeline._log_event(cursor, doc_id, "Analysis", f"Analysis completed: Brand {analysis_res['monitored_brand']}, Sentiment: {analysis_res['sentiment']}, Risk: {analysis_res['risk_level']} ({analysis_res['risk_score']}/100)", now_str)

        # Step 7: Alert Engine
        alert_data = None
        if AlertService.should_generate_alert(analysis_res):
            alert_obj = AlertService.create_alert(
                article_data={
                    "article_id": art_id,
                    "document_id": doc_id,
                    "publication": publication,
                    "page_number": 1,
                    "language": detected_lang
                },
                analysis=analysis_res
            )
            alert_data = alert_obj
            cursor.execute("""
                INSERT INTO alerts (alert_id, article_id, document_id, brand, publication, page, language, sentiment, risk, score, generated_at, status, evidence_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                alert_obj["alert_id"], alert_obj["article_id"], alert_obj["document_id"],
                alert_obj["brand"], alert_obj["publication"], alert_obj["page"],
                alert_obj["language"], alert_obj["sentiment"], alert_obj["risk"],
                alert_obj["score"], alert_obj["generated_at"], alert_obj["status"],
                alert_obj["evidence_id"]
            ))

            ProcessingPipeline._log_event(cursor, doc_id, "Alert Generation", f"HIGH PRIORITY ALERT GENERATED: {alert_obj['alert_id']} ({alert_obj['risk']} Risk)", now_str)

        cursor.execute("UPDATE documents SET status = 'Processed' WHERE document_id = ?", (doc_id,))
        if should_close:
            conn.commit()
            conn.close()

        return {
            "document_id": doc_id,
            "article_id": art_id,
            "publication": publication,
            "language": detected_lang,
            "sentiment": analysis_res["sentiment"],
            "risk_level": analysis_res["risk_level"],
            "alert": alert_data
        }

    @staticmethod
    def _log_event(cursor, doc_id: str, stage: str, message: str, timestamp: str):
        event_id = f"EVT-{uuid.uuid4().hex[:8].upper()}"
        cursor.execute("""
            INSERT INTO processing_events (event_id, document_id, stage, message, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (event_id, doc_id, stage, message, timestamp))
