from fastapi import FastAPI
from ingestion import router as ingestion_router
from sentiment import router as sentiment_router

app = FastAPI(title="Customer Feedback RAG System")

# Register routers
app.include_router(ingestion_router.router, prefix="/api")
app.include_router(sentiment_router.router, prefix="/api")

@app.get("/")
def health_check():
    return {"status": "ok", "message": "Customer Feedback RAG API running"}
