"""
エントリ CRUD ユースケース
"""
import logging
import uuid
from datetime import datetime
from typing import Optional

from domain.models import Entry, RelatedEntry
from domain.repositories import EntryRepository

logger = logging.getLogger(__name__)


class EntryService:
    def __init__(self, repo: EntryRepository, tag_suggester=None, embedder=None) -> None:
        self._repo = repo
        self._tag_suggester = tag_suggester
        self._embedder = embedder

    def list_entries(self) -> list[Entry]:
        return self._repo.find_all()

    def get_entry(self, entry_id: str) -> Optional[Entry]:
        return self._repo.find_by_id(entry_id)

    def get_related(self, entry_id: str) -> list[RelatedEntry]:
        return self._repo.find_related(entry_id)

    def create_entry(
        self,
        title: str,
        content: str,
        mood: Optional[str],
        date: str,
        tags: list[str],
        auto_tags: bool,
    ) -> Entry:
        resolved_tags = list(tags)
        if auto_tags and self._tag_suggester:
            try:
                existing = self._repo.list_existing_tags()
                suggested = self._tag_suggester.suggest(title, content, existing)
                resolved_tags = list(dict.fromkeys(resolved_tags + suggested))
            except Exception as e:
                logger.warning("タグ自動生成に失敗しました: %s", e)

        entry = Entry(
            id=str(uuid.uuid4()),
            title=title,
            content=content,
            mood=mood,
            date=date,
            created_at=datetime.now().isoformat(),
            tags=resolved_tags,
        )
        saved = self._repo.save(entry)

        if self._embedder:
            try:
                embedding = self._embedder.embed_document(saved.title, saved.content)
                self._repo.save_embedding(saved.id, embedding)
            except Exception as e:
                logger.warning("埋め込み生成に失敗しました (entry: %s): %s", saved.id, e)

        return self._repo.find_by_id(saved.id)

    def update_entry(
        self,
        entry_id: str,
        title: Optional[str],
        content: Optional[str],
        mood: Optional[str],
        date: Optional[str],
        tags: Optional[list[str]],
        auto_tags: bool,
    ) -> Optional[Entry]:
        fields = {
            k: v
            for k, v in {
                "title": title,
                "content": content,
                "mood": mood,
                "date": date,
            }.items()
            if v is not None
        }

        resolved_tags = tags
        if auto_tags and self._tag_suggester:
            try:
                current = self._repo.find_by_id(entry_id)
                new_title = title or current.title
                new_content = content or current.content
                existing = self._repo.list_existing_tags()
                suggested = self._tag_suggester.suggest(new_title, new_content, existing)
                base = list(tags) if tags is not None else []
                resolved_tags = list(dict.fromkeys(base + suggested))
            except Exception as e:
                logger.warning("タグ自動生成に失敗しました: %s", e)

        updated = self._repo.update(entry_id, fields, resolved_tags)
        if updated and (title is not None or content is not None) and self._embedder:
            try:
                embedding = self._embedder.embed_document(updated.title, updated.content)
                self._repo.save_embedding(entry_id, embedding)
            except Exception as e:
                logger.warning("埋め込み再生成に失敗しました (entry: %s): %s", entry_id, e)

        return self._repo.find_by_id(entry_id)

    def delete_entry(self, entry_id: str) -> bool:
        return self._repo.delete(entry_id)
