"""
ドメインモデル — フレームワーク非依存の純粋なデータクラス
"""
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Entry:
    id: str
    title: str
    content: str
    date: str
    created_at: str
    mood: Optional[str] = None
    tags: list[str] = field(default_factory=list)


@dataclass
class RelatedEntry:
    id: str
    title: str
    date: str
    mood: Optional[str] = None
    shared_tags: list[str] = field(default_factory=list)
