
from ui.nicegui_ui import main
from fastapi import FastAPI, Query
from pipeline_services.orchestration_service import identify_and_check_claims
from fastapi.middleware.cors import CORSMiddleware
from models import FactCheckRequest, FactCheckResponse, ClaimResult
from fastapi import HTTPException
import traceback
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


app = FastAPI(title="FactChecker API", description="AI-driven fact checking with multilayer RAG pipeline")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "chrome-extension://*",  # Allow Chrome extensions
        "http://localhost:3000",
        "http://localhost:8080",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "name": "FactChecker API",
        "version": "1.0.0",
        "endpoints": {
            "POST /fact-check": "Check facts in text",
            "POST /gemini_query?text=<text>": "Quick Gemini fact check (extension)",
            "POST /minicheck_query?text=<text>": "Quick MiniCheck fact check (extension)",
            "GET /health": "Health check",
            "GET /pipelines": "List available pipelines"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/pipelines")
async def list_pipelines():
    from pipeline_services.pipeline_factory import get_available_pipelines
    return {"pipelines": get_available_pipelines()}

@app.post("/fact-check", response_model=FactCheckResponse)
async def fact_check(request: FactCheckRequest):
    try:
        result = identify_and_check_claims(
            content=request.content,
            pipeline_type=request.pipeline,
            num_sources=request.num_sources,
            max_claims=request.max_claims
        )
        
        return FactCheckResponse(
            claims=[ClaimResult(**claim) for claim in result.get('claims', [])],
            total_claims=len(result.get('claims', [])),
            pipeline=request.pipeline
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Fact checking failed: {str(e)}")

@app.post("/gemini_query", response_model=FactCheckResponse)
async def gemini_query(text: str = Query(..., description="Text to fact-check")):
    """Query endpoint for browser extension using Gemini pipeline."""
    try:
        logger.info(f"Received gemini_query request with text: {text[:100]}")
        result = identify_and_check_claims(
            content=text,
            pipeline_type='gemini',
            num_sources=20,
            max_claims=10
        )
        
        return FactCheckResponse(
            claims=[ClaimResult(**claim) for claim in result.get('claims', [])],
            total_claims=len(result.get('claims', [])),
            pipeline='gemini'
        )
    except Exception as e:
        logger.error(f"Error in gemini_query: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Fact checking failed: {str(e)}")

@app.post("/minicheck_query", response_model=FactCheckResponse)
async def minicheck_query(text: str = Query(..., description="Text to fact-check")):
    """Query endpoint for browser extension using MiniCheck pipeline."""
    try:
        logger.info(f"Received minicheck_query request with text: {text[:100]}")
        result = identify_and_check_claims(
            content=text,
            pipeline_type='minicheck',
            num_sources=20,
            max_claims=10
        )
        
        return FactCheckResponse(
            claims=[ClaimResult(**claim) for claim in result.get('claims', [])],
            total_claims=len(result.get('claims', [])),
            pipeline='minicheck'
        )
    except Exception as e:
        logger.error(f"Error in minicheck_query: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Fact checking failed: {str(e)}")


if __name__ == "__main__":
    main()