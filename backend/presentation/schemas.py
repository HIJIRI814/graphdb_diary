"""
Pydantic リクエスト / レスポンス スキーマ
"""
from typing import Optional
from pydantic import BaseModel


# ── Entries ───────────────────────────────────────────────────────────────────

class EntryCreate(BaseModel):
    title: str
    content: str
    mood: Optional[str] = None
    date: str
    tags: list[str] = []
    auto_tags: bool = False


class EntryUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    mood: Optional[str] = None
    date: Optional[str] = None
    tags: Optional[list[str]] = None
    auto_tags: bool = False


class EntryResponse(BaseModel):
    id: str
    title: str
    content: str
    mood: Optional[str]
    date: str
    created_at: str
    tags: list[str] = []


class RelatedEntryResponse(BaseModel):
    id: str
    title: str
    date: str
    mood: Optional[str]
    shared_tags: list[str] = []


# ── AI ────────────────────────────────────────────────────────────────────────

class SuggestTagsRequest(BaseModel):
    title: str
    content: str


class SuggestTagsResponse(BaseModel):
    tags: list[str]


class SemanticSearchResult(EntryResponse):
    score: float
