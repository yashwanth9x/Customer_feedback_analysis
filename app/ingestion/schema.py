from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime

class FeedbackItem(BaseModel):
    id: str = Field(..., description="Unique document ID")
    text: str = Field(..., description="Raw feedback text")
    locale: str = Field(..., description="Language code (BCP-47)")
    channel: Optional[str] = Field(None, description="Feedback channel e.g. survey, ticket")
    metadata: Optional[Dict[str, str]] = Field(default_factory=dict)

class IngestRequest(BaseModel):
    schema_version: str = Field(..., description="Schema version for validation")
    tenant: str = Field(..., description="Tenant/customer ID")
    items: List[FeedbackItem]

class IngestResponse(BaseModel):
    tenant: str
    schema_version: str
    ingested_count: int
    errors: Optional[List[str]] = []
    timestamp: datetime = Field(default_factory=datetime.utcnow)
