from fastapi import APIRouter

from ..ai_service import get_ai_service
from ..schemas import AIAnalysis, TextIn

router = APIRouter(prefix="/api/ai", tags=["ai"])


@router.post("/analyze", response_model=AIAnalysis)
def analyze(payload: TextIn):
    """Classify severity/category, summarize, and suggest a resolution."""
    return get_ai_service().analyze(payload.title, payload.description)


@router.post("/summarize")
def summarize(payload: TextIn):
    return {"summary": get_ai_service().summarize(payload.title, payload.description)}
