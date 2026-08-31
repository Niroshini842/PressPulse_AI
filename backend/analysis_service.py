import re
from datetime import datetime

from config import MONITORED_BRAND as _MONITORED_BRAND


class AnalysisService:
    MONITORED_BRAND = _MONITORED_BRAND

    @staticmethod
    def analyze_article(translated_text: str, original_text: str, publication: str, language: str) -> dict:
        """
        Analyzes translated article text for sentiment, risk score, crisis indicators, and entity mentions.
        Calculates deterministic metrics for PayU brand monitoring.
        """
        text_upper = (translated_text + " " + original_text).upper()
        
        # Check brand mention
        brand_detected = "PAYU" in text_upper or "पेयू" in original_text or "పేయు" in original_text or "பேயூ" in original_text
        
        entities = []
        if brand_detected:
            entities.append({"name": "PayU", "type": "Monitored Brand", "confidence": 0.99})
        if "RBI" in text_upper or "RESERVE BANK" in text_upper or "आरबीआई" in original_text or "ఆర్‌బీఐ" in original_text:
            entities.append({"name": "Reserve Bank of India (RBI)", "type": "Regulatory Body", "confidence": 0.96})
        if "NIRMALA SITHARAMAN" in text_upper or "वित्त मंत्री" in original_text:
            entities.append({"name": "Nirmala Sitharaman", "type": "Government Official", "confidence": 0.95})
        if "CHENNAI" in text_upper or "சென்னை" in original_text:
            entities.append({"name": "Chennai Regional Bureau", "type": "Location", "confidence": 0.90})

        # Negative & Risk Keywords
        negative_keywords = ["FLAW", "OUTAGE", "STUCK", "LOSS", "PROBE", "WARNING", "VULNERABILITY", "VIOLATION", "COMPLAINT", "INQUIRY", "SECURITY", "CRISIS", "FAIL"]
        positive_keywords = ["EXPANSION", "GROWTH", "SPEEDS", "LAUNCH", "NEW", "PARTNERSHIP", "SUCCESS", "AWARD"]

        neg_count = sum(1 for kw in negative_keywords if kw in text_upper)
        pos_count = sum(1 for kw in positive_keywords if kw in text_upper)

        if neg_count > pos_count and neg_count >= 2:
            sentiment = "Negative"
            if neg_count >= 4 or "PROBE" in text_upper or "VULNERABILITY" in text_upper or "STUCK" in text_upper or "WARNING" in text_upper or "INQUIRY" in text_upper:
                risk_level = "High"
                risk_score = min(98, 75 + neg_count * 5)
                crisis_indicator = True
            else:
                risk_level = "Medium"
                risk_score = 65
                crisis_indicator = False
        elif pos_count > neg_count:
            sentiment = "Positive"
            risk_level = "Low"
            risk_score = 15
            crisis_indicator = False
        else:
            sentiment = "Neutral"
            risk_level = "Low" if neg_count == 0 else "Medium"
            risk_score = 25 if neg_count == 0 else 50
            crisis_indicator = False

        summary = f"Article from {publication} ({language}) regarding {AnalysisService.MONITORED_BRAND}. Sentiment assessed as {sentiment} with {risk_level} risk score ({risk_score}/100)."

        return {
            "monitored_brand": AnalysisService.MONITORED_BRAND,
            "brand_detected": brand_detected,
            "sentiment": sentiment,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "summary": summary,
            "crisis_indicator": crisis_indicator,
            "entities": entities,
            "timestamp": datetime.now().isoformat()
        }
