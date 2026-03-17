"""
FastAPI 依存性注入 — サービスのファクトリ関数
"""
from fastapi import Depends
from neo4j import Session

from infrastructure.neo4j.driver import get_session
from infrastructure.neo4j.entry_repository import Neo4jEntryRepository
from infrastructure.ai.clients import TagSuggester, QueryRewriter, Embedder
from application.entry_service import EntryService
from application.search_service import SearchService
from application.ai_service import AIService

# AI クライアントはステートレスなのでモジュールレベルで共有
_tag_suggester = TagSuggester()
_query_rewriter = QueryRewriter()
_embedder = Embedder()


def get_entry_service(session: Session = Depends(get_session)) -> EntryService:
    repo = Neo4jEntryRepository(session)
    return EntryService(repo, _tag_suggester, _embedder)


def get_search_service(session: Session = Depends(get_session)) -> SearchService:
    return SearchService(Neo4jEntryRepository(session))


def get_ai_service(session: Session = Depends(get_session)) -> AIService:
    repo = Neo4jEntryRepository(session)
    return AIService(repo, _tag_suggester, _query_rewriter, _embedder)
