"""
検索ユースケース
"""
from typing import Optional

from domain.models import Entry
from domain.repositories import EntryRepository


class SearchService:
    def __init__(self, repo: EntryRepository) -> None:
        self._repo = repo

    def search(
        self,
        q: Optional[str],
        tags: Optional[list[str]],
        from_date: Optional[str],
        to_date: Optional[str],
    ) -> list[Entry]:
        return self._repo.search(q, tags, from_date, to_date)

    def list_tags(self) -> list[str]:
        return self._repo.list_tags()
