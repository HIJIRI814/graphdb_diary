"""
Neo4j ドライバー設定・セッション提供・スキーマ初期化
"""
import os

from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

_driver = GraphDatabase.driver(
    os.getenv("NEO4J_URI", "bolt://localhost:7687"),
    auth=(
        os.getenv("NEO4J_USER", "neo4j"),
        os.getenv("NEO4J_PASSWORD", "password123"),
    ),
)


def get_driver():
    return _driver


def get_session():
    with _driver.session() as session:
        yield session


def init_constraints() -> None:
    with _driver.session() as session:
        session.run(
            "CREATE CONSTRAINT entry_id IF NOT EXISTS FOR (e:Entry) REQUIRE e.id IS UNIQUE"
        )
        session.run(
            "CREATE CONSTRAINT tag_name IF NOT EXISTS FOR (t:Tag) REQUIRE t.name IS UNIQUE"
        )


def init_vector_index() -> None:
    """voyage-multilingual-2: 1024次元コサイン類似度インデックス"""
    with _driver.session() as session:
        session.run(
            """
            CREATE VECTOR INDEX entry_embedding IF NOT EXISTS
            FOR (e:Entry) ON (e.embedding)
            OPTIONS {indexConfig: {
                `vector.dimensions`: 1024,
                `vector.similarity_function`: 'cosine'
            }}
            """
        )
