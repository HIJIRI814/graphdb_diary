"""
AI クライアント
  - TagSuggester   : Ollama でタグ提案
  - QueryRewriter  : Ollama でクエリ書き換え
  - Embedder       : Voyage AI でベクトル化
"""
import json
import os
import re

import ollama
import voyageai

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://host.docker.internal:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")
EMBEDDING_MODEL = "voyage-multilingual-2"

_ollama_client: ollama.Client | None = None
_voyage_client: voyageai.Client | None = None


def _ollama() -> ollama.Client:
    global _ollama_client
    if _ollama_client is None:
        _ollama_client = ollama.Client(host=OLLAMA_HOST)
    return _ollama_client


def _voyage() -> voyageai.Client:
    global _voyage_client
    if _voyage_client is None:
        _voyage_client = voyageai.Client(api_key=os.getenv("VOYAGE_API_KEY"))
    return _voyage_client


def _chat(prompt: str) -> str:
    resp = _ollama().chat(
        model=OLLAMA_MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    return resp.message.content.strip()


class TagSuggester:
    def suggest(
        self,
        title: str,
        content: str,
        existing_tags: list[str] | None = None,
    ) -> list[str]:
        hint = (
            f"\n参考（既存タグの例）: {', '.join(existing_tags)}"
            if existing_tags
            else ""
        )
        text = _chat(
            "日記エントリに適切なタグを提案してください。\n"
            f"タイトル: {title}\n"
            f"本文: {content[:600]}"
            f"{hint}\n\n"
            "JSON配列で5個以内の短いタグを返してください（日本語または英語）。\n"
            '例: ["プログラミング", "学習", "neo4j"]\n'
            "タグのみ返してください。説明は不要です。"
        )
        match = re.search(r"\[.*?\]", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
        return []


class QueryRewriter:
    def rewrite(self, query: str) -> str:
        return _chat(
            "日記の検索キーワードを生成するタスクです。\n"
            "検索クエリを、日記の本文に出てきそうな日本語の単語・フレーズのみに変換してください。\n\n"
            "例1:\nクエリ: ランニングについて書いた日\n変換: ランニング 走った 公園 距離 タイム 体調 運動\n\n"
            "例2:\nクエリ: プログラミングで詰まったとき\n変換: バグ エラー 詰まった 解決 ハマった デバッグ コード\n\n"
            f"クエリ: {query}\n変換:"
        )


class Embedder:
    def embed_document(self, title: str, content: str) -> list[float]:
        result = _voyage().embed(
            [f"{title}\n\n{content}"],
            model=EMBEDDING_MODEL,
            input_type="document",
        )
        return result.embeddings[0]

    def embed_query(self, text: str) -> list[float]:
        result = _voyage().embed([text], model=EMBEDDING_MODEL, input_type="query")
        return result.embeddings[0]
