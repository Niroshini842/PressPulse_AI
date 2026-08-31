import os
import uuid
from datetime import datetime
from PIL import Image

try:
    import pypdf
    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False

class IngestionService:
    @staticmethod
    def inspect_and_ingest(
        file_path: str,
        publication: str = "Unknown Publication",
        edition: str = "Main Edition",
        source_type: str = "ePaper PDF",
        custom_date: str = None
    ) -> dict:
        """
        Inspects incoming PDF or Image file, determines if it is a text-based or scanned PDF/image,
        registers document records and pages.
        """
        abs_path = os.path.abspath(file_path)
        filename = os.path.basename(file_path)
        doc_id = f"DOC-{uuid.uuid4().hex[:8].upper()}"
        ingest_time = datetime.now().isoformat()
        date_str = custom_date or datetime.now().strftime("%Y-%m-%d")

        is_pdf = filename.lower().endswith(".pdf")
        is_scanned = True
        extracted_text_stream = ""
        page_count = 1

        if is_pdf and PYPDF_AVAILABLE:
            try:
                reader = pypdf.PdfReader(abs_path)
                page_count = len(reader.pages)
                full_text = ""
                for page in reader.pages:
                    t = page.extract_text() or ""
                    full_text += t
                
                if len(full_text.strip()) > 100:
                    is_scanned = False
                    extracted_text_stream = full_text.strip()
            except Exception as e:
                print(f"Error inspecting PDF text stream: {e}. Treating as scanned PDF.")
                is_scanned = True

        return {
            "document_id": doc_id,
            "publication": publication,
            "edition": edition,
            "date": date_str,
            "source_type": source_type,
            "filename": filename,
            "file_path": file_path,
            "page_count": page_count,
            "is_scanned": 1 if is_scanned else 0,
            "extracted_text_stream": extracted_text_stream,
            "ingestion_timestamp": ingest_time,
            "status": "Ingested",
            "detection_label": "Scanned PDF detected → OCR required" if is_scanned else "Text PDF detected"
        }
