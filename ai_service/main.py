from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import os

from agents.shopify_agent import ShopifyAnalyticsAgent

app = FastAPI(
    title="Shopify AI Analytics Service",
    description="AI-powered analytics for Shopify stores",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response models
class QuestionRequest(BaseModel):
    store_id: str
    question: str

class AnalysisResponse(BaseModel):
    answer: str
    confidence: str
    shopifyql_query: Optional[str] = None
    data_points: Optional[Dict[str, Any]] = None

# Initialize agent
agent = ShopifyAnalyticsAgent()

@app.get("/")
async def root():
    return {
        "service": "Shopify AI Analytics",
        "version": "1.0.0",
        "endpoints": {
            "analyze": "POST /api/v1/analyze",
            "health": "GET /health"
        }
    }

@app.post("/api/v1/analyze")
async def analyze_question(request: QuestionRequest):
    """
    Process natural language questions about Shopify analytics
    """
    try:
        print(f"[AI Service] Processing question for store: {request.store_id}")
        print(f"[AI Service] Question: {request.question}")
        
        result = agent.process_question(
            store_id=request.store_id,
            question=request.question
        )
        
        print(f"[AI Service] Response ready with confidence: {result['confidence']}")
        
        return AnalysisResponse(
            answer=result["answer"],
            confidence=result["confidence"],
            shopifyql_query=result.get("shopifyql_query"),
            data_points=result.get("data_points")
        )
        
    except Exception as e:
        print(f"[AI Service] Error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Failed to process question",
                "message": str(e)
            }
        )

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "Shopify AI Analytics",
        "timestamp": __import__("datetime").datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.getenv("PORT", 5001)),
        log_level="info"
    )