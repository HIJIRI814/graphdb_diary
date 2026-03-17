from typing import Optional, List

from fastapi import APIRouter, Depends, Query

from application.search_service import SearchService
from presentation.deps import get_search_service
from presentation.schemas import EntryResponse

router = APIRouter(prefix="/search", tags=["search"])


@router.get("/", response_model=list[EntryResponse])
def search_entries(
    q: Optional[str] = Query(None),
    tags: Optional[List[str]] = Query(default=None),
    from_date: Optional[str] = Query(None),
    to_date: Optional[str] = Query(None),
    service: SearchService = Depends(get_search_service),
):
    entries = service.search(q, tags, from_date, to_date)
    return [
        EntryResponse(
            id=e.id,
            title=e.title,
            content=e.content,
            mood=e.mood,
            date=e.date,
            created_at=e.created_at,
            tags=e.tags,
        )
        for e in entries
    ]


@router.get("/tags", response_model=list[str])
def list_tags(service: SearchService = Depends(get_search_service)):
    return service.list_tags()
