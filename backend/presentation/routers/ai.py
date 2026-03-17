from fastapi import APIRouter, Depends, HTTPException, Query

from application.ai_service import AIService
from presentation.deps import get_ai_service
from presentation.schemas import (
    SuggestTagsRequest,
    SuggestTagsResponse,
    SemanticSearchResult,
)

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/suggest-tags", response_model=SuggestTagsResponse)
def suggest_tags(
    req: SuggestTagsRequest,
    service: AIService = Depends(get_ai_service),
):
    tags = service.suggest_tags(req.title, req.content)
    return SuggestTagsResponse(tags=tags)


@router.get("/search", response_model=list[SemanticSearchResult])
def semantic_search(
    q: str = Query(..., description="自然言語クエリ"),
    k: int = Query(5, ge=1, le=20),
    min_score: float = Query(0.63, ge=0.0, le=1.0),
    service: AIService = Depends(get_ai_service),
):
    try:
        results = service.semantic_search(q, k, min_score)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"埋め込み生成に失敗しました: {e}")

    return [
        SemanticSearchResult(
            id=entry.id,
            title=entry.title,
            content=entry.content,
            mood=entry.mood,
            date=entry.date,
            created_at=entry.created_at,
            tags=entry.tags,
            score=score,
        )
        for entry, score in results
    ]
