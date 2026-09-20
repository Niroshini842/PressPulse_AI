import re
from datetime import datetime

from config import MONITORED_BRAND as _MONITORED_BRAND


class AnalysisService:
    MONITORED_BRAND = _MONITORED_BRAND

    NEGATIVE_SIGNALS = {
        "FLAW": 18, "OUTAGE": 22, "STUCK": 18, "LOSS": 14, "PROBE": 24,
        "WARNING": 16, "VULNERABILITY": 24, "VIOLATION": 22, "COMPLAINT": 12,
        "INQUIRY": 18, "SECURITY": 14, "CRISIS": 25, "FAIL": 16,
    }
    POSITIVE_SIGNALS = {
        "EXPANSION": 12, "GROWTH": 12, "SPEEDS": 8, "LAUNCH": 8,
        "NEW": 5, "PARTNERSHIP": 12, "SUCCESS": 10, "AWARD": 10,
    }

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

        # Score weighted, deduplicated signals so repeated words cannot inflate risk.
        negative_matches = [kw for kw in AnalysisService.NEGATIVE_SIGNALS if kw in text_upper]
        positive_matches = [kw for kw in AnalysisService.POSITIVE_SIGNALS if kw in text_upper]
        negative_weight = sum(AnalysisService.NEGATIVE_SIGNALS[kw] for kw in negative_matches)
        positive_weight = sum(AnalysisService.POSITIVE_SIGNALS[kw] for kw in positive_matches)
        net_risk = max(0, negative_weight - positive_weight)

        if net_risk >= 20:
            sentiment = "Negative"
            if net_risk >= 45 or any(signal in negative_matches for signal in ("PROBE", "VULNERABILITY", "STUCK", "WARNING", "INQUIRY")):
                risk_level = "High"
                risk_score = min(98, 55 + net_risk)
                crisis_indicator = True
            else:
                risk_level = "Medium"
                risk_score = min(74, 45 + net_risk)
                crisis_indicator = False
        elif positive_weight > negative_weight:
            sentiment = "Positive"
            risk_level = "Low"
            risk_score = max(5, 25 - min(15, positive_weight // 4))
            crisis_indicator = False
        else:
            sentiment = "Neutral"
            risk_level = "Low" if negative_weight == 0 else "Medium"
            risk_score = 25 if negative_weight == 0 else min(50, 25 + negative_weight // 2)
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
            "signals": {
                "negative": negative_matches,
                "positive": positive_matches,
                "negative_weight": negative_weight,
                "positive_weight": positive_weight,
            },
            "timestamp": datetime.now().isoformat()
        }
