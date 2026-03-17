"""
Neo4j → N-Triples エクスポートスクリプト

使い方:
  # ローカルから直接実行（Neo4j が localhost:7687 で動いている前提）
  python export_ntriples.py > output.nt

  # ファイル指定
  python export_ntriples.py -o output.nt

  # Bolt URI / 認証を上書き
  NEO4J_URI=bolt://localhost:7687 NEO4J_USER=neo4j NEO4J_PASSWORD=pass python export_ntriples.py

出力例:
  <http://example.org/entry/uuid123> <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://example.org/vocab/Entry> .
  <http://example.org/entry/uuid123> <http://example.org/vocab/title> "新しいプロジェクト始動" .
  ...
"""

import argparse
import os
import sys
from urllib.parse import quote as urlquote

from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

# ── 設定 ──────────────────────────────────────────────
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password123")

BASE = "http://example.org/"
RDF_TYPE = "<http://www.w3.org/1999/02/22-rdf-syntax-ns#type>"
XSD_STRING = "^^<http://www.w3.org/2001/XMLSchema#string>"
XSD_DATE = "^^<http://www.w3.org/2001/XMLSchema#date>"
XSD_DATETIME = "^^<http://www.w3.org/2001/XMLSchema#dateTime>"


# ── URI ヘルパー ──────────────────────────────────────
def entry_uri(entry_id: str) -> str:
    return f"<{BASE}entry/{urlquote(entry_id, safe='')}>"


def tag_uri(name: str) -> str:
    return f"<{BASE}tag/{urlquote(name, safe='')}>"


def prop(local: str) -> str:
    return f"<{BASE}vocab/{local}>"


# ── N-Triples リテラル エスケープ ──────────────────────
def escape_literal(value: str) -> str:
    """N-Triples 仕様に従い文字列をエスケープする。"""
    return (
        value
        .replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )


def string_literal(value: str) -> str:
    return f'"{escape_literal(value)}"'


def date_literal(value: str) -> str:
    # ISO 日付 (YYYY-MM-DD) はそのまま xsd:date として扱う
    return f'"{escape_literal(value)}"{XSD_DATE}'


def datetime_literal(value: str) -> str:
    return f'"{escape_literal(value)}"{XSD_DATETIME}'


# ── トリプル生成 ──────────────────────────────────────
def triple(s: str, p: str, o: str) -> str:
    return f"{s} {p} {o} ."


def export(driver, out):
    def emit(s, p, o):
        print(triple(s, p, o), file=out)

    with driver.session() as session:
        # ── Entry ノード ──────────────────────────────
        entries = session.run(
            "MATCH (e:Entry) RETURN e.id AS id, e.title AS title, "
            "e.content AS content, e.mood AS mood, "
            "e.date AS date, e.createdAt AS createdAt "
            "ORDER BY e.date"
        )
        for rec in entries:
            s = entry_uri(rec["id"])
            emit(s, RDF_TYPE, f"<{BASE}vocab/Entry>")
            emit(s, prop("id"), string_literal(rec["id"]))
            emit(s, prop("title"), string_literal(rec["title"]))
            emit(s, prop("content"), string_literal(rec["content"]))
            if rec["mood"]:
                emit(s, prop("mood"), string_literal(rec["mood"]))
            if rec["date"]:
                emit(s, prop("date"), date_literal(rec["date"]))
            if rec["createdAt"]:
                emit(s, prop("createdAt"), datetime_literal(rec["createdAt"]))

        # ── Tag ノード ────────────────────────────────
        tags = session.run("MATCH (t:Tag) RETURN t.name AS name ORDER BY t.name")
        for rec in tags:
            s = tag_uri(rec["name"])
            emit(s, RDF_TYPE, f"<{BASE}vocab/Tag>")
            emit(s, prop("name"), string_literal(rec["name"]))

        # ── TAGGED リレーションシップ ──────────────────
        rels = session.run(
            "MATCH (e:Entry)-[:TAGGED]->(t:Tag) "
            "RETURN e.id AS entry_id, t.name AS tag_name "
            "ORDER BY e.date, t.name"
        )
        for rec in rels:
            emit(
                entry_uri(rec["entry_id"]),
                prop("tagged"),
                tag_uri(rec["tag_name"]),
            )


# ── main ─────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="Neo4j のデータを N-Triples 形式でエクスポートする"
    )
    parser.add_argument(
        "-o", "--output",
        metavar="FILE",
        help="出力先ファイル (省略時は標準出力)",
    )
    args = parser.parse_args()

    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    try:
        driver.verify_connectivity()
    except Exception as e:
        print(f"Neo4j への接続に失敗しました: {e}", file=sys.stderr)
        sys.exit(1)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            export(driver, f)
        print(f"書き出し完了: {args.output}", file=sys.stderr)
    else:
        export(driver, sys.stdout)

    driver.close()


if __name__ == "__main__":
    main()
