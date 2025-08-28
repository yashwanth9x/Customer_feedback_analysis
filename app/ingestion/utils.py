# app/ingestion/utils.py
import re
from typing import Optional

# Enhanced PII patterns
PII_PATTERNS = {
    "email": r"[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
    "phone": r"(\+?1[-.\s]?)?(\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4})",
    "ssn": r"\b\d{3}-?\d{2}-?\d{4}\b",
    "credit_card": r"\b(?:\d{4}[-\s]?){3}\d{4}\b",
    "ip_address": r"\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b"
}

def redact_pii(text: str, replacement: str = "[REDACTED]") -> str:
    """
    Redacts common PII patterns from text
    
    Args:
        text: Input text
        replacement: String to replace PII with
        
    Returns:
        Text with PII redacted
    """
    if not text:
        return text
        
    result = text
    for pii_type, pattern in PII_PATTERNS.items():
        result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
    
    return result

def normalize_text(text: str) -> str:
    """
    Cleans and normalizes feedback text
    
    Args:
        text: Raw text to normalize
        
    Returns:
        Normalized text
    """
    if not text:
        return ""
        
    # Basic cleaning
    text = text.strip()
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove excessive punctuation
    text = re.sub(r'[!]{2,}', '!', text)
    text = re.sub(r'[?]{2,}', '?', text)
    text = re.sub(r'[.]{2,}', '...', text)
    
    # Remove excessive capitalization but preserve intentional caps
    if text.isupper() and len(text) > 10:
        text = text.capitalize()
    
    return text

def extract_metadata_from_text(text: str) -> dict:
    """
    Extract useful metadata from text content
    
    Args:
        text: Input text
        
    Returns:
        Dictionary with extracted metadata
    """
    metadata = {}
    
    # Text statistics
    metadata["char_count"] = len(text)
    metadata["word_count"] = len(text.split())
    metadata["sentence_count"] = len(re.split(r'[.!?]+', text))
    
    # Detect urgency keywords
    urgency_words = ["urgent", "asap", "immediately", "emergency", "critical"]
    metadata["urgency_detected"] = any(word in text.lower() for word in urgency_words)
    
    # Detect question
    metadata["contains_question"] = "?" in text
    
    # Detect caps (shouting)
    metadata["excessive_caps"] = len(re.findall(r'[A-Z]', text)) > len(text) * 0.5
    
    return metadata

def validate_locale(locale: str) -> bool:
    """
    Validate if locale follows BCP-47 standard
    
    Args:
        locale: Locale string to validate
        
    Returns:
        True if valid locale format
    """
    # Basic BCP-47 validation
    pattern = r'^[a-z]{2,3}(-[A-Z]{2})?$'
    return bool(re.match(pattern, locale))

def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename for safe storage
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Remove path separators and dangerous characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Limit length
    if len(filename) > 255:
        name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
        filename = name[:250] + ('.' + ext if ext else '')
    
    return filename