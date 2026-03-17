"""
AI ユースケース（タグ提案・セマンティック検索）
"""
from domain.models import Entry
from domain.repositories import EntryRepository


class AIService:
    def __init__(
        self,
        repo: EntryRepository,
        tag_suggester=None,
        query_rewriter=None,
        embedder=None,
    ) -> None:
        self._repo = repo
        self._tag_suggester = tag_suggester
        self._query_rewriter = query_rewriter
        self._embedder = embedder

    def suggest_tags(self, title: str, content: str) -> list[str]:
        existing = self._repo.list_existing_tags()
        return self._tag_suggester.suggest(title, content, existing)

    def semantic_search(
        self,
        q: str,
        k: int,
        min_score: float,
    ) -> list[tuple[Entry, float]]:
        rewritten = q
        if self._query_rewriter:
            try:
                rewritten = self._query_rewriter.rewrite(q)
            except Exception:
                pass  # 書き換え失敗時は元のクエリをそのまま使う

        embedding = self._embedder.embed_query(rewritten)
        return self._repo.semantic_search(embedding, k, min_score, fetch_k=k * 4)
