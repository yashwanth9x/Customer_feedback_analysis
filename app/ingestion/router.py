# app/ingestion/router.py
from fastapi import APIRouter, HTTPException, UploadFile, File, Query
from .schema import IngestRequest, IngestResponse
from .service import IngestionService
import pandas as pd
import json

router = APIRouter(prefix="/ingest", tags=["Ingestion"])

# -------- JSON API Payload --------
@router.post("/", response_model=IngestResponse)
async def ingest_feedback(request: IngestRequest):
    """Ingest feedback via JSON payload"""
    try:
        return IngestionService.process(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# -------- CSV Upload --------
@router.post("/csv", response_model=IngestResponse)
async def ingest_csv(
    tenant: str = Query(..., description="Tenant identifier"), 
    schema_version: str = Query(..., description="Schema version"),
    file: UploadFile = File(..., description="CSV file to upload")
):
    """Ingest feedback via CSV file upload"""
    try:
        # Validate file type
        if not file.filename.endswith('.csv'):
            raise HTTPException(status_code=400, detail="File must be a CSV")
        
        # Read CSV
        df = pd.read_csv(file.file)
        
        # Validate required columns
        required_cols = ['id', 'text', 'locale']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            raise HTTPException(
                status_code=400, 
                detail=f"Missing required columns: {missing_cols}"
            )
        
        # Convert to records and build request
        items = df.to_dict(orient="records")
        ingest_request = IngestRequest(
            schema_version=schema_version,
            tenant=tenant,
            items=[
                {
                    "id": str(row["id"]),
                    "text": str(row["text"]),
                    "locale": str(row.get("locale", "en-US")),
                    "channel": row.get("channel"),
                    "metadata": {
                        k: str(v) for k, v in row.items() 
                        if k not in ["id", "text", "locale", "channel"] and pd.notna(v)
                    }
                }
                for row in items
            ]
        )
        
        return IngestionService.process(ingest_request)

    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="CSV file is empty")
    except pd.errors.ParserError as e:
        raise HTTPException(status_code=400, detail=f"CSV parsing failed: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"CSV ingestion failed: {str(e)}")

# -------- JSON File Upload --------
@router.post("/json", response_model=IngestResponse)
async def ingest_json(
    tenant: str = Query(..., description="Tenant identifier"),
    schema_version: str = Query(..., description="Schema version"), 
    file: UploadFile = File(..., description="JSON file to upload")
):
    """Ingest feedback via JSON file upload"""
    try:
        # Validate file type
        if not file.filename.endswith('.json'):
            raise HTTPException(status_code=400, detail="File must be JSON")
            
        data = json.load(file.file)
        
        # Handle different JSON structures
        if isinstance(data, dict) and "items" in data:
            items = data["items"]
        elif isinstance(data, list):
            items = data
        else:
            raise HTTPException(status_code=400, detail="Invalid JSON structure")

        ingest_request = IngestRequest(
            schema_version=schema_version,
            tenant=tenant,
            items=items
        )
        return IngestionService.process(ingest_request)

    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"JSON ingestion failed: {str(e)}")

# -------- Webhook Ingestion --------
@router.post("/webhook", response_model=IngestResponse)
async def ingest_webhook(request: dict):
    """Accepts raw webhook payloads from ticketing/survey platforms"""
    try:
        ingest_request = IngestRequest(**request)
        return IngestionService.process(ingest_request)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Webhook processing failed: {str(e)}")