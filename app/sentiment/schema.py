# sentiment/schema.py
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

# --- Common Base Models ---
class BaseItem(BaseModel):
    id: str
    text: str
    locale: str = "en-US"
    channel: str = "web"
    trace_id: Optional[str] = None

class BaseRequest(BaseModel):
    items: List[BaseItem]
    schema_version: str = "v1"

# --- Span Models for Text Positioning ---
class AspectSpan(BaseModel):
    start: int
    end: int
    text: str

class IssueSpan(BaseModel):
    start: int
    end: int
    text: str

# --- Aspect Sentiment Models ---
class AspectSentiment(BaseModel):
    aspect: str
    label: str
    confidence: float
    spans: List[AspectSpan]

# --- Sentiment Models ---
class SentimentResult(BaseModel):
    id: str
    label: str
    confidence: float
    aspects: List[AspectSentiment]
    uncertainty_factors: List[str] = []
    locale: str
    channel: str
    trace_id: Optional[str] = None
    model_version: str
    latency_ms: int
    schema_version: str

class SentimentRequest(BaseRequest):
    pass

class SentimentResponse(BaseModel):
    results: List[SentimentResult]
    model_version: str
    p95_latency_ms: Optional[int] = None

# --- Issue Detection Models ---
class IssueItem(BaseModel):
    id: str
    issue_id: str
    taxonomy_path: str
    confidence: float
    spans: List[IssueSpan]

class IssueDetectResult(BaseModel):
    id: str
    issues: List[IssueItem]
    locale: str
    channel: str
    trace_id: Optional[str] = None
    latency_ms: int
    model_version: str
    schema_version: str

class IssueDetectRequest(BaseRequest):
    pass

class IssueDetectResponse(BaseModel):
    results: List[IssueDetectResult]
    model_version: str
    p95_latency_ms: Optional[int] = None