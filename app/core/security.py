"""
Security utilities for secret redaction and sanitization
Prevents API keys and sensitive data from appearing in logs
"""

import re
import logging
from typing import Pattern


# Patterns to detect and redact secrets
SECRET_PATTERNS: list[tuple[str, Pattern]] = [
    ("OpenAI API Key", re.compile(r"sk-[a-zA-Z0-9]{20,}", re.IGNORECASE)),
    ("Generic API Key", re.compile(r"['\"]?api[_-]?key['\"]?\s*[:=]\s*['\"]?([a-zA-Z0-9]{20,})['\"]?", re.IGNORECASE)),
    ("NEWS_API_KEY", re.compile(r"NEWS_API_KEY['\"]?\s*[:=]\s*['\"]?([a-zA-Z0-9]{20,})['\"]?", re.IGNORECASE)),
    ("OPENAI_API_KEY", re.compile(r"OPENAI_API_KEY['\"]?\s*[:=]\s*['\"]?([a-zA-Z0-9-]{20,})['\"]?", re.IGNORECASE)),
    ("Bearer Token", re.compile(r"Bearer\s+([a-zA-Z0-9\-_.]{20,})", re.IGNORECASE)),
    ("Long Hex Token", re.compile(r"\b[a-f0-9]{32,}\b", re.IGNORECASE)),
]

REDACTION_TEXT = "***REDACTED***"


def redact_secrets(text: str) -> str:
    """
    Redact API keys and secrets from text
    
    Args:
        text: Input text that may contain secrets
        
    Returns:
        Text with secrets replaced by REDACTION_TEXT
    """
    if not text:
        return text
    
    redacted = text
    
    for pattern_name, pattern in SECRET_PATTERNS:
        redacted = pattern.sub(REDACTION_TEXT, redacted)
    
    return redacted


class SecretRedactionFilter(logging.Filter):
    """
    Logging filter that redacts secrets from log records
    Apply this globally to prevent accidental secret logging
    """
    
    def filter(self, record: logging.LogRecord) -> bool:
        """
        Filter log record by redacting secrets from message
        
        Args:
            record: Log record to filter
            
        Returns:
            True (always allow record, but modify message)
        """
        # Redact secrets from message
        if hasattr(record, 'msg') and isinstance(record.msg, str):
            record.msg = redact_secrets(record.msg)
        
        # Redact from args if present
        if hasattr(record, 'args') and record.args:
            if isinstance(record.args, dict):
                record.args = {k: redact_secrets(str(v)) for k, v in record.args.items()}
            elif isinstance(record.args, (list, tuple)):
                record.args = tuple(redact_secrets(str(arg)) for arg in record.args)
        
        return True


def install_secret_redaction_filter():
    """
    Install SecretRedactionFilter on root logger
    Call this early in application startup
    """
    root_logger = logging.getLogger()
    
    # Check if filter already installed
    for filter_obj in root_logger.filters:
        if isinstance(filter_obj, SecretRedactionFilter):
            return  # Already installed
    
    # Add filter
    redaction_filter = SecretRedactionFilter()
    root_logger.addFilter(redaction_filter)
    
    logger = logging.getLogger(__name__)
    logger.info("✅ Secret redaction filter installed on root logger")


def sanitize_for_logging(data: dict, max_length: int = 200) -> dict:
    """
    Sanitize dictionary for safe logging
    
    Args:
        data: Dictionary to sanitize
        max_length: Maximum length for string values
        
    Returns:
        Sanitized copy of data
    """
    sanitized = {}
    
    for key, value in data.items():
        # Skip sensitive keys entirely
        if any(sensitive in key.lower() for sensitive in ['api_key', 'password', 'secret', 'token']):
            sanitized[key] = REDACTION_TEXT
            continue
        
        # Truncate long strings
        if isinstance(value, str):
            if len(value) > max_length:
                sanitized[key] = value[:max_length] + "..."
            else:
                sanitized[key] = redact_secrets(value)
        elif isinstance(value, dict):
            sanitized[key] = sanitize_for_logging(value, max_length)
        elif isinstance(value, (list, tuple)):
            sanitized[key] = [
                sanitize_for_logging(item, max_length) if isinstance(item, dict) else item
                for item in value[:5]  # Limit list size
            ]
        else:
            sanitized[key] = value
    
    return sanitized
