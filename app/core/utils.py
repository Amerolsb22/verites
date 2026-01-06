# utils.py
from langdetect import detect
from datetime import datetime

def clean_text(text: str) -> str:
    return text.replace('\n', ' ').strip()

def detect_language(text: str) -> str:
    try:
        return detect(text)
    except:
        return "unknown"

def current_timestamp():
    return datetime.utcnow().isoformat()
