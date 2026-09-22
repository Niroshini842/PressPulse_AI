import re
import hashlib
import logging
from datetime import datetime

from config import MONITORED_BRAND as _MONITORED_BRAND

logger = logging.getLogger("presspulse.analysis")

class AnalysisService:
    MONITORED_BRAND = _MONITORED_BRAND

    CRISIS_SIGNALS = {
        "FRAUD": 30, "SCAM": 30, "OUTAGE": 25, "DATA LEAK": 35, "CYBERATTACK": 35,
        "REGULATORY PENALTY": 30, "RBI BAN": 35, "LICENSE REVOKED": 35, "LAWSUIT": 25,
        "MONEY LAUNDERING": 35, "INVESTIGATION": 20, "SYSTEM DOWN": 25
    }

    NEGATIVE_SIGNALS = {
        "FLAW": 15, "OUTAGE": 20, "STUCK": 15, "LOSS": 12, "PROBE": 18,
        "WARNING": 15, "VULNERABILITY": 20, "VULNERABILITIES": 20, "VIOLATION": 18, "COMPLAINT": 12,
        "INQUIRY": 15, "CRISIS": 20, "FAIL": 15, "ARRESTED": 15, "FIRING": 18,
        "GAMBLING": 15, "DEN": 12, "ACCUSED": 12, "AUDIT": 15
    }

    POSITIVE_SIGNALS = {
        "EXPANSION": 12, "GROWTH": 12, "SPEEDS": 8, "LAUNCH": 10,
        "PARTNERSHIP": 12, "SUCCESS": 10, "AWARD": 10, "PROFIT": 12,
        "RECORD": 8, "APPROVED": 10
    }

    @staticmethod
    def analyze_article(translated_text: str, original_text: str, publication: str, language: str) -> dict:
        """
        Analyzes article text objectively:
        1. Detects entities (PayU, RBI, Government officials, Locations) only if actually present.
        2. Computes sentiment and risk score from actual article content.
        3. Generates a factual summary based on extracted article text.
        """
        full_text = ((translated_text or "") + "\n" + (original_text or "")).strip()

        # Handle missing or insufficient article text
        if not full_text or len(full_text) < 15 or "Analysis unavailable — insufficient article text" in full_text:
            logger.info(f"[SENTIMENT] text_length={len(full_text)} text_hash=NONE brand=None sentiment=Neutral risk_score=0")
            return {
                "monitored_brand": "None",
                "brand_detected": False,
                "sentiment": "Neutral",
                "risk_level": "Low",
                "risk_score": 0,
                "summary": "Analysis unavailable — insufficient article text",
                "crisis_indicator": False,
                "entities": [],
                "signals": {"negative": [], "positive": [], "crisis": []},
                "timestamp": datetime.now().isoformat()
            }

        text_upper = full_text.upper()
        text_hash = hashlib.sha256(full_text.encode('utf-8')).hexdigest()[:8]

        # Step 1: Objective Entity Detection
        payu_keywords = ["PAYU", "पेयू", "పేయు", "பேயூ", "PAYU PAYMENTS", "PAYU INDIA"]
        brand_detected = any(kw in text_upper for kw in payu_keywords)

        entities = []
        if brand_detected:
            entities.append({"name": "PayU", "type": "Monitored Brand", "confidence": 0.99})

        if any(rbi_kw in text_upper for rbi_kw in ["RBI", "RESERVE BANK", "आरबीआई", "ఆర్‌బీఐ"]):
            entities.append({"name": "Reserve Bank of India (RBI)", "type": "Regulatory Body", "confidence": 0.96})

        if any(gov_kw in text_upper for gov_kw in ["NIRMALA SITHARAMAN", "GOVERNMENT OF INDIA", "CRIME BRANCH", "GOA POLICE"]):
            entities.append({"name": "Goa Police / Authority", "type": "Government Official", "confidence": 0.95})

        if any(loc_kw in text_upper for loc_kw in ["PANAJI", "PORVORIM", "CHENNAI", "MUMBAI", "GOA"]):
            entities.append({"name": "Regional Location", "type": "Location", "confidence": 0.90})

        # Step 2: Context Extraction & Brand Focus
        monitored_brand_name = AnalysisService.MONITORED_BRAND if brand_detected else "None"

        # Step 3: Sentiment & Risk Analysis from Actual Article Text
        negative_matches = [kw for kw in AnalysisService.NEGATIVE_SIGNALS if kw in text_upper]
        positive_matches = [kw for kw in AnalysisService.POSITIVE_SIGNALS if kw in text_upper]
        crisis_matches = [kw for kw in AnalysisService.CRISIS_SIGNALS if kw in text_upper]

        neg_weight = sum(AnalysisService.NEGATIVE_SIGNALS[kw] for kw in negative_matches)
        pos_weight = sum(AnalysisService.POSITIVE_SIGNALS[kw] for kw in positive_matches)
        crisis_weight = sum(AnalysisService.CRISIS_SIGNALS[kw] for kw in crisis_matches)

        # Risk Score Calculation (0 to 100) derived strictly from actual text signal weights
        if crisis_matches and brand_detected:
            # High Risk Brand Crisis
            sentiment = "Negative"
            risk_level = "High"
            risk_score = min(98, 70 + crisis_weight)
            crisis_indicator = True
        elif neg_weight > pos_weight + 20:
            sentiment = "Negative"
            if neg_weight >= 40:
                risk_level = "Medium" if not brand_detected else "High"
                risk_score = min(74, 40 + neg_weight // 2)
            else:
                risk_level = "Medium"
                risk_score = min(55, 30 + neg_weight // 2)
            crisis_indicator = False
        elif pos_weight > neg_weight:
            sentiment = "Positive"
            risk_level = "Low"
            risk_score = max(5, 20 - pos_weight // 2)
            crisis_indicator = False
        else:
            sentiment = "Neutral"
            risk_level = "Low" if neg_weight < 15 else "Medium"
            risk_score = 15 if neg_weight < 15 else min(45, 20 + neg_weight // 2)
            crisis_indicator = False

        # Log sentiment execution with text hash and length for strict verification & auditability
        logger.info(
            f"[SENTIMENT] text_length={len(full_text)} text_hash={text_hash} "
            f"brand={monitored_brand_name} sentiment={sentiment} risk_score={risk_score}"
        )

        # Step 4: Factual Summary Generation from Actual Text Stream
        lines = [l.strip() for l in (translated_text or original_text or "").split('\n') if len(l.strip()) > 10]
        
        # Pick first 2 informative non-header lines
        summary_sentences = []
        for line in lines:
            if not any(skip in line.lower() for skip in ["monday", "september", "page ", "rni no", "regd no", "local"]):
                summary_sentences.append(line)
                if len(summary_sentences) >= 2:
                    break

        if summary_sentences:
            extracted_summary = " ".join(summary_sentences)
            if len(extracted_summary) > 220:
                extracted_summary = extracted_summary[:217] + "..."
        else:
            extracted_summary = f"Article published in {publication} ({language})."

        if brand_detected:
            summary = f"{extracted_summary} [Monitored Brand Mentioned: PayU | Sentiment: {sentiment}]"
        else:
            summary = extracted_summary

        return {
            "monitored_brand": monitored_brand_name,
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
                "crisis": crisis_matches,
            },
            "timestamp": datetime.now().isoformat()
        }
