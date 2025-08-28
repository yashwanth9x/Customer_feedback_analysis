# app/sentiment/model_loader.py
from transformers import pipeline
import re
from typing import List, Tuple
import os

# Model configuration
MODEL_NAME = "cardiffnlp/twitter-xlm-roberta-base-sentiment"
MODEL_VERSION = "xlm-roberta-v1.0"

# Cache the pipeline
_sentiment_pipeline = None

def get_sentiment_pipeline():
    """Get cached sentiment analysis pipeline"""
    global _sentiment_pipeline
    if _sentiment_pipeline is None:
        try:
            _sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model=MODEL_NAME,
                return_all_scores=False,
                device=-1  # CPU inference
            )
        except Exception as e:
            print(f"Error loading sentiment model: {e}")
            # Fallback to default model
            _sentiment_pipeline = pipeline("sentiment-analysis", device=-1)
    
    return _sentiment_pipeline

# Issue taxonomy mapping
ISSUE_TAXONOMY = {
    "delivery": "operations/delivery",
    "shipping": "operations/delivery", 
    "packaging": "operations/packaging",
    "billing": "finance/billing",
    "payment": "finance/payment",
    "refund": "finance/refund",
    "staff": "service/staff",
    "support": "service/support",
    "customer_service": "service/support",
    "product_quality": "product/quality",
    "product_defect": "product/defect",
    "website": "technical/website",
    "app": "technical/mobile_app",
    "login": "technical/authentication"
}

# Aspect detection keywords
ASPECT_KEYWORDS = {
    "delivery": [
        "deliver", "delivery", "shipped", "shipping", "arrive", "arrival", 
        "late", "delay", "fast", "quick", "slow", "on time"
    ],
    "packaging": [
        "package", "packaging", "box", "wrapped", "damaged", "broken",
        "secure", "protection", "bubble wrap"
    ],
    "billing": [
        "bill", "billing", "charge", "charged", "invoice", "payment",
        "expensive", "cheap", "price", "cost", "fee"
    ],
    "staff": [
        "staff", "employee", "service", "help", "support", "representative",
        "rude", "helpful", "friendly", "professional", "polite"
    ],
    "product_quality": [
        "quality", "defect", "broken", "faulty", "excellent", "poor",
        "durable", "cheap", "premium", "disappointing"
    ],
    "website": [
        "website", "site", "page", "loading", "slow", "fast", "bug",
        "error", "interface", "navigation"
    ]
}

def detect_aspects(text: str, locale: str = "en-US") -> List[Tuple[str, str, float, List[Tuple[int, int]]]]:
    """
    Detect aspects in text using keyword matching
    
    Returns:
        List of (aspect, sentiment_label, confidence, spans)
    """
    text_lower = text.lower()
    detected_aspects = []
    
    for aspect, keywords in ASPECT_KEYWORDS.items():
        spans = []
        aspect_confidence = 0.0
        
        # Find keyword matches
        for keyword in keywords:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            matches = list(re.finditer(pattern, text_lower))
            
            for match in matches:
                spans.append((match.start(), match.end()))
                # Higher confidence for exact matches
                aspect_confidence = max(aspect_confidence, 0.7)
        
        if spans:
            # Determine sentiment for this aspect based on context
            aspect_sentiment = _get_aspect_sentiment(text_lower, aspect, keywords)
            
            detected_aspects.append((
                aspect,
                aspect_sentiment["label"], 
                aspect_sentiment["confidence"] * aspect_confidence,
                spans
            ))
    
    return detected_aspects

def _get_aspect_sentiment(text: str, aspect: str, keywords: List[str]) -> dict:
    """
    Determine sentiment for a specific aspect based on surrounding context
    """
    # Simple rule-based sentiment for aspects
    positive_words = [
        "good", "great", "excellent", "amazing", "fast", "quick", 
        "helpful", "friendly", "professional", "perfect", "love"
    ]
    negative_words = [
        "bad", "terrible", "awful", "slow", "late", "rude", "poor",
        "broken", "damaged", "disappointing", "hate", "worst"
    ]
    
    # Count positive/negative words near aspect keywords
    pos_count = sum(1 for word in positive_words if word in text)
    neg_count = sum(1 for word in negative_words if word in text)
    
    if neg_count > pos_count:
        return {"label": "neg", "confidence": 0.8}
    elif pos_count > neg_count:
        return {"label": "pos", "confidence": 0.8}
    else:
        return {"label": "neu", "confidence": 0.6}