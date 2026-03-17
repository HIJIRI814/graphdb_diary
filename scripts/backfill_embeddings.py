"""
既存エントリに embedding を付与するバックフィルスクリプト。

使い方:
  # .env にキーを設定した後
  docker cp scripts/backfill_embeddings.py diary-backend:/tmp/
  docker compose exec backend python /tmp/backfill_embeddings.py

  # ローカルから直接実行する場合
  cd backend && python ../scripts/backfill_embeddings.py
"""

import sys
import os
import time

# ローカル実行: ../backend、コンテナ内実行: /app
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
sys.path.insert(0, "/app")

from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from db import driver
from ai import embed_document, make_embed_text


def backfill():
    with driver.session() as session:
        records = list(
            session.run(
                """
                MATCH (e:Entry)
                WHERE e.embedding IS NULL
                RETURN e.id AS id, e.title AS title, e.content AS content
                ORDER BY e.date
                """
            )
        )

        if not records:
            print("埋め込みのないエントリはありません。")
            driver.close()
            return

        print(f"{len(records)} 件のエントリに埋め込みを生成します...")

        for i, rec in enumerate(records):
            text = make_embed_text(rec["title"], rec["content"])

            # レートリミットに当たったらリトライ（無料プラン: 3 RPM）
            for attempt in range(5):
                try:
                    embedding = embed_document(text)
                    break
                except Exception as e:
                    wait = 60 * (attempt + 1)
                    print(f"  レートリミット、{wait}秒待機します... ({e})")
                    time.sleep(wait)
            else:
                print(f"  ✗ スキップ: {rec['title']} (リトライ上限)")
                continue

            session.run(
                "MATCH (e:Entry {id: $id}) SET e.embedding = $embedding",
                id=rec["id"],
                embedding=embedding,
            )
            print(f"  ✓ {rec['title']}")
            if i < len(records) - 1:
                time.sleep(21)  # 無料プラン: 3 RPM = 20秒/リクエスト

        count = session.run(
            "MATCH (e:Entry) WHERE e.embedding IS NOT NULL RETURN count(e) AS n"
        ).single()["n"]
        print(f"\n完了: 埋め込み付きエントリ {count} 件")

    driver.close()


if __name__ == "__main__":
    backfill()
