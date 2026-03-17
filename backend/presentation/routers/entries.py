from fastapi import APIRouter, Depends, HTTPException

from application.entry_service import EntryService
from presentation.deps import get_entry_service
from presentation.schemas import (
    EntryCreate,
    EntryUpdate,
    EntryResponse,
    RelatedEntryResponse,
)

router = APIRouter(prefix="/entries", tags=["entries"])


def _to_response(entry) -> EntryResponse:
    return EntryResponse(
        id=entry.id,
        title=entry.title,
        content=entry.content,
        mood=entry.mood,
        date=entry.date,
        created_at=entry.created_at,
        tags=entry.tags,
    )


@router.get("/", response_model=list[EntryResponse])
def list_entries(service: EntryService = Depends(get_entry_service)):
    return [_to_response(e) for e in service.list_entries()]


@router.post("/", response_model=EntryResponse, status_code=201)
def create_entry(body: EntryCreate, service: EntryService = Depends(get_entry_service)):
    entry = service.create_entry(
        title=body.title,
        content=body.content,
        mood=body.mood,
        date=body.date,
        tags=body.tags,
        auto_tags=body.auto_tags,
    )
    return _to_response(entry)


@router.get("/{entry_id}", response_model=EntryResponse)
def get_entry(entry_id: str, service: EntryService = Depends(get_entry_service)):
    entry = service.get_entry(entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    return _to_response(entry)


@router.get("/{entry_id}/related", response_model=list[RelatedEntryResponse])
def get_related(entry_id: str, service: EntryService = Depends(get_entry_service)):
    return [
        RelatedEntryResponse(
            id=r.id,
            title=r.title,
            date=r.date,
            mood=r.mood,
            shared_tags=r.shared_tags,
        )
        for r in service.get_related(entry_id)
    ]


@router.put("/{entry_id}", response_model=EntryResponse)
def update_entry(
    entry_id: str,
    body: EntryUpdate,
    service: EntryService = Depends(get_entry_service),
):
    entry = service.get_entry(entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    updated = service.update_entry(
        entry_id=entry_id,
        title=body.title,
        content=body.content,
        mood=body.mood,
        date=body.date,
        tags=body.tags,
        auto_tags=body.auto_tags,
    )
    return _to_response(updated)


@router.delete("/{entry_id}", status_code=204)
def delete_entry(entry_id: str, service: EntryService = Depends(get_entry_service)):
    if not service.delete_entry(entry_id):
        raise HTTPException(status_code=404, detail="Entry not found")
