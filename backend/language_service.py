import re

class LanguageDetectionService:
    @staticmethod
    def detect_language(text: str) -> dict:
        """
        Detects Indian regional languages vs English based on script ranges & keyword markers.
        Supported: Hindi (Devanagari), Telugu, Tamil, Marathi, Bengali, English.
        """
        if not text or len(text.strip()) == 0:
            return {"language": "English", "confidence": 0.95, "script": "Latin"}

        # Unicode script patterns
        hindi_devanagari = len(re.findall(r'[\u0900-\u097F]', text))
        telugu = len(re.findall(r'[\u0C00-\u0C7F]', text))
        tamil = len(re.findall(r'[\u0B80-\u0BFF]', text))
        bengali = len(re.findall(r'[\u0980-\u09FF]', text))
        
        total_len = len(text)
        
        # Check script dominance
        if telugu > 5 or "ఈనాడు" in text or "పేయు" in text:
            return {
                "language": "Telugu",
                "confidence": min(0.98, 0.90 + (telugu / max(total_len, 10)) * 0.1),
                "script": "Telugu"
            }
        elif tamil > 5 or "தினகரன்" in text or "பேயூ" in text:
            return {
                "language": "Tamil",
                "confidence": min(0.97, 0.89 + (tamil / max(total_len, 10)) * 0.1),
                "script": "Tamil"
            }
        elif hindi_devanagari > 5 or "जागरण" in text or "पेयू" in text:
            # Differentiate Hindi vs Marathi if Marathi specific words appear
            if "आहे" in text or "नाही" in text:
                return {"language": "Marathi", "confidence": 0.94, "script": "Devanagari"}
            return {
                "language": "Hindi",
                "confidence": min(0.98, 0.92 + (hindi_devanagari / max(total_len, 10)) * 0.1),
                "script": "Devanagari"
            }
        elif bengali > 5:
            return {"language": "Bengali", "confidence": 0.95, "script": "Bengali"}
        else:
            return {"language": "English", "confidence": 0.99, "script": "Latin"}
