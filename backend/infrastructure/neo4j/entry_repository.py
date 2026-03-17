"""
Neo4j による EntryRepository 実装
"""
from typing import Optional

from neo4j import Session

from domain.models import Entry, RelatedEntry
from domain.repositories import EntryRepository


class Neo4jEntryRepository(EntryRepository):
    def __init__(self, session: Session) -> None:
        self._s = session

    # ── private ───────────────────────────────────────────────────────────────

    def _to_entry(self, record) -> Entry:
        e = record["e"]
        return Entry(
            id=e["id"],
            title=e["title"],
            content=e["content"],
            mood=e.get("mood"),
            date=e["date"],
            created_at=e["createdAt"],
            tags=record["tags"],
        )

    # ── EntryRepository ───────────────────────────────────────────────────────

    def find_all(self) -> list[Entry]:
        result = self._s.run(
            """
            MATCH (e:Entry)
            OPTIONAL MATCH (e)-[:TAGGED]->(t:Tag)
            RETURN e, collect(t.name) AS tags
            ORDER BY e.date DESC
            """
        )
        return [self._to_entry(r) for r in result]

    def find_by_id(self, entry_id: str) -> Optional[Entry]:
        result = self._s.run(
            """
            MATCH (e:Entry {id: $id})
            OPTIONAL MATCH (e)-[:TAGGED]->(t:Tag)
            RETURN e, collect(t.name) AS tags
            """,
            id=entry_id,
        )
        record = result.single()
        return self._to_entry(record) if record else None

    def save(self, entry: Entry) -> Entry:
        self._s.run(
            """
            CREATE (e:Entry {id: $id, title: $title, content: $content,
                             mood: $mood, date: $date, createdAt: $created_at})
            """,
            id=entry.id,
            title=entry.title,
            content=entry.content,
            mood=entry.mood,
            date=entry.date,
            created_at=entry.created_at,
        )
        if entry.tags:
            self._attach_tags(entry.id, entry.tags)
        return self.find_by_id(entry.id)

    def update(
        self,
        entry_id: str,
        fields: dict,
        tags: Optional[list[str]] = None,
    ) -> Optional[Entry]:
        if fields:
            set_clause = ", ".join(f"e.{k} = ${k}" for k in fields)
            self._s.run(
                f"MATCH (e:Entry {{id: $id}}) SET {set_clause}",
                id=entry_id,
                **fields,
            )
        if tags is not None:
            self._s.run(
                "MATCH (e:Entry {id: $id})-[r:TAGGED]->() DELETE r",
                id=entry_id,
            )
            if tags:
                self._attach_tags(entry_id, tags)
        return self.find_by_id(entry_id)

    def delete(self, entry_id: str) -> bool:
        result = self._s.run(
            "MATCH (e:Entry {id: $id}) DETACH DELETE e RETURN count(e) AS deleted",
            id=entry_id,
        )
        return result.single()["deleted"] > 0

    def find_related(self, entry_id: str, limit: int = 5) -> list[RelatedEntry]:
        result = self._s.run(
            """
            MATCH (e:Entry {id: $id})-[:TAGGED]->(t:Tag)<-[:TAGGED]-(rel:Entry)
            WHERE rel.id <> $id
            RETURN DISTINCT rel, collect(t.name) AS shared_tags
            ORDER BY rel.date DESC
            LIMIT $limit
            """,
            id=entry_id,
            limit=limit,
        )
        return [
            RelatedEntry(
                id=r["rel"]["id"],
                title=r["rel"]["title"],
                date=r["rel"]["date"],
                mood=r["rel"].get("mood"),
                shared_tags=r["shared_tags"],
            )
            for r in result
        ]

    def search(
        self,
        q: Optional[str],
        tags: Optional[list[str]],
        from_date: Optional[str],
        to_date: Optional[str],
    ) -> list[Entry]:
        params: dict = {}

        if tags:
            match_clause = (
                "MATCH (e:Entry)-[:TAGGED]->(ft:Tag) WHERE ft.name IN $filter_tags"
                " WITH DISTINCT e"
            )
            params["filter_tags"] = tags
        else:
            match_clause = "MATCH (e:Entry)"

        conditions = []
        if q:
            conditions.append(
                "(toLower(e.title) CONTAINS toLower($q)"
                " OR toLower(e.content) CONTAINS toLower($q))"
            )
            params["q"] = q
        if from_date:
            conditions.append("e.date >= $from_date")
            params["from_date"] = from_date
        if to_date:
            conditions.append("e.date <= $to_date")
            params["to_date"] = to_date

        where_clause = ("WHERE " + " AND ".join(conditions)) if conditions else ""
        cypher = f"""
            {match_clause}
            {where_clause}
            WITH e
            OPTIONAL MATCH (e)-[:TAGGED]->(tag:Tag)
            RETURN e, collect(tag.name) AS tags
            ORDER BY e.date DESC
        """
        return [self._to_entry(r) for r in self._s.run(cypher, **params)]

    def list_tags(self) -> list[str]:
        result = self._s.run(
            """
            MATCH (t:Tag)<-[:TAGGED]-(:Entry)
            RETURN t.name AS name, count(*) AS cnt
            ORDER BY cnt DESC
            """
        )
        return [r["name"] for r in result]

    def list_existing_tags(self) -> list[str]:
        result = self._s.run("MATCH (t:Tag) RETURN t.name AS name ORDER BY t.name")
        return [r["name"] for r in result]

    def save_embedding(self, entry_id: str, embedding: list[float]) -> None:
        self._s.run(
            "MATCH (e:Entry {id: $id}) SET e.embedding = $embedding",
            id=entry_id,
            embedding=embedding,
        )

    def semantic_search(
        self,
        embedding: list[float],
        k: int,
        min_score: float,
        fetch_k: int,
    ) -> list[tuple[Entry, float]]:
        result = self._s.run(
            """
            CALL db.index.vector.queryNodes('entry_embedding', $fetch_k, $embedding)
            YIELD node AS e, score
            WHERE score >= $min_score
            OPTIONAL MATCH (e)-[:TAGGED]->(t:Tag)
            RETURN e, collect(t.name) AS tags, score
            ORDER BY score DESC
            LIMIT $k
            """,
            fetch_k=fetch_k,
            embedding=embedding,
            min_score=min_score,
            k=k,
        )
        return [
            (
                Entry(
                    id=r["e"]["id"],
                    title=r["e"]["title"],
                    content=r["e"]["content"],
                    mood=r["e"].get("mood"),
                    date=r["e"]["date"],
                    created_at=r["e"]["createdAt"],
                    tags=r["tags"],
                ),
                round(r["score"], 4),
            )
            for r in result
        ]

    # ── helper ────────────────────────────────────────────────────────────────

    def _attach_tags(self, entry_id: str, tags: list[str]) -> None:
        self._s.run(
            """
            MATCH (e:Entry {id: $id})
            UNWIND $tags AS tag_name
            MERGE (t:Tag {name: tag_name})
            MERGE (e)-[:TAGGED]->(t)
            """,
            id=entry_id,
            tags=tags,
        )
