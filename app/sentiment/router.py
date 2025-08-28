# sentiment/router.py
from fastapi import APIRouter, HTTPException
from .service import SentimentService, IssueService
from .schema import SentimentRequest, SentimentResponse, IssueDetectRequest, IssueDetectResponse

router = APIRouter()

@router.post("/classify/sentiment", response_model=SentimentResponse)
async def classify_sentiment(request: SentimentRequest):
    """Classify sentiment and detect aspects for customer feedback"""
    try:
        return SentimentService.classify(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sentiment classification failed: {str(e)}")

@router.post("/detect/issues", response_model=IssueDetectResponse)
async def detect_issues(request: IssueDetectRequest):
    """Detect specific issues in customer feedback using taxonomy"""
    try:
        return IssueService.detect(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Issue detection failed: {str(e)}")