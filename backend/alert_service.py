import uuid
from datetime import datetime

class AlertService:
    @staticmethod
    def should_generate_alert(analysis: dict) -> bool:
        """
        Determines whether an alert should be created based on risk and sentiment rules.
        Trigger: (Brand == 'PayU' AND Sentiment == 'Negative') OR Risk == 'High'
        """
        is_payu = analysis.get("monitored_brand") == "PayU" and analysis.get("brand_detected", True)
        is_negative = analysis.get("sentiment") == "Negative"
        is_high_risk = analysis.get("risk_level") == "High" or analysis.get("risk_score", 0) >= 75

        return (is_payu and is_negative) or is_high_risk

    @staticmethod
    def create_alert(article_data: dict, analysis: dict) -> dict:
        alert_id = f"ALT-{uuid.uuid4().hex[:8].upper()}"
        evidence_id = article_data.get("article_id") or article_data.get("document_id")

        return {
            "alert_id": alert_id,
            "article_id": article_data.get("article_id"),
            "document_id": article_data.get("document_id"),
            "brand": analysis.get("monitored_brand", "PayU"),
            "publication": article_data.get("publication"),
            "page": article_data.get("page_number", 1),
            "language": article_data.get("language"),
            "sentiment": analysis.get("sentiment"),
            "risk": analysis.get("risk_level"),
            "score": analysis.get("risk_score"),
            "generated_at": datetime.now().isoformat(),
            "status": "New",
            "evidence_id": evidence_id
        }
