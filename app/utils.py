from datetime import datetime
from langdetect import detect

def current_timestamp():
    return datetime.utcnow().isoformat()

def clean_text(text: str) -> str:
    return text.replace('\n', ' ').strip()

def detect_language(text: str) -> str:
    try:
        return detect(text)
    except:
        return "unknown"
