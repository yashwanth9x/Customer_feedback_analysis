# app/ingestion/service.py
from .schema import IngestRequest, IngestResponse
from .utils import redact_pii, normalize_text
from .storage import store_feedback
from datetime import datetime

class IngestionService:

    @staticmethod
    def process(request: IngestRequest) -> IngestResponse:
        """
        Process ingestion request - validate, clean, and store feedback items
        """
        errors = []
        processed_items = []

        for item in request.items:
            try:
                # Clean and process text
                clean_text = normalize_text(redact_pii(item.text))
                
                processed_item = {
                    "id": item.id,
                    "text": clean_text,
                    "original_text": item.text,  # Keep original for debugging
                    "locale": item.locale,
                    "channel": item.channel or "unknown",
                    "metadata": item.metadata or {},
                    "processed_at": datetime.utcnow().isoformat()
                }
                
                processed_items.append(processed_item)
                
            except Exception as e:
                errors.append(f"Item {item.id}: {str(e)}")
                continue

        # Store processed items using storage layer
        try:
            store_feedback(request.tenant, processed_items)
        except Exception as e:
            errors.append(f"Storage error: {str(e)}")

        return IngestResponse(
            tenant=request.tenant,
            schema_version=request.schema_version,
            ingested_count=len(processed_items),
            errors=errors,
            timestamp=datetime.utcnow()
        )