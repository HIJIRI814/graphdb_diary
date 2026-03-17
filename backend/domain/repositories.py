"""
リポジトリインターフェース — インフラ実装への依存を逆転させる
"""
from abc import ABC, abstractmethod
from typing import Optional

from domain.models import Entry, RelatedEntry


class EntryRepository(ABC):
    @abstractmethod
    def find_all(self) -> list[Entry]: ...

    @abstractmethod
    def find_by_id(self, entry_id: str) -> Optional[Entry]: ...

    @abstractmethod
    def save(self, entry: Entry) -> Entry: ...

    @abstractmethod
    def update(
        self,
        entry_id: str,
        fields: dict,
        tags: Optional[list[str]] = None,
    ) -> Optional[Entry]: ...

    @abstractmethod
    def delete(self, entry_id: str) -> bool: ...

    @abstractmethod
    def find_related(self, entry_id: str, limit: int = 5) -> list[RelatedEntry]: ...

    @abstractmethod
    def search(
        self,
        q: Optional[str],
        tags: Optional[list[str]],
        from_date: Optional[str],
        to_date: Optional[str],
    ) -> list[Entry]: ...

    @abstractmethod
    def list_tags(self) -> list[str]: ...

    @abstractmethod
    def list_existing_tags(self) -> list[str]: ...

    @abstractmethod
    def save_embedding(self, entry_id: str, embedding: list[float]) -> None: ...

    @abstractmethod
    def semantic_search(
        self,
        embedding: list[float],
        k: int,
        min_score: float,
        fetch_k: int,
    ) -> list[tuple[Entry, float]]: ...
