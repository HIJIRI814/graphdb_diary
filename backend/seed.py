"""
テストデータ投入スクリプト
  python seed.py
"""
import uuid
from datetime import datetime
from infrastructure.neo4j.driver import get_driver
driver = get_driver()

ENTRIES = [
    {
        "date": "2026-03-01",
        "title": "新しいプロジェクト始動",
        "mood": "great",
        "content": (
            "今日から新しい個人プロジェクトを始めた。"
            "グラフDBを使った日記アプリで、Neo4jとFastAPIを組み合わせる構成にした。\n\n"
            "最初はどこから手をつけていいか迷ったけど、まずはデータモデルから設計することにした。"
            "エントリ同士をタグでつなぐ発想がおもしろいと思う。"
            "グラフDBらしい使い方ができるか楽しみ。"
        ),
        "tags": ["プログラミング", "neo4j", "個人開発"],
    },
    {
        "date": "2026-03-03",
        "title": "Dockerのボリューム設定でハマった",
        "mood": "bad",
        "content": (
            "フロントエンドのホットリロードがDockerで全然動かなくて3時間溶けた。\n\n"
            "原因はmacOSのDockerがinotifyに対応していないこと。"
            "`usePolling: true` をvite.configに追加したら一発で解決した。"
            "node_modulesをanonymous volumeで守るのも忘れてたのが痛かった。\n\n"
            "こういう地味なハマりが一番時間を食う。でも解決できたのでよし。"
        ),
        "tags": ["プログラミング", "docker", "トラブルシューティング"],
    },
    {
        "date": "2026-03-05",
        "title": "近所の公園でランニング再開",
        "mood": "good",
        "content": (
            "久しぶりに走った。3ヶ月ぶりくらい。\n\n"
            "最初の1kmはきつかったけど、そのあとはリズムに乗れた。"
            "桜のつぼみがちらほら見えてきた。あと2週間くらいで咲きそう。\n\n"
            "帰ってきてプロテイン飲んで、シャワー浴びたらすごく気分がよかった。"
            "週3くらいで続けたい。"
        ),
        "tags": ["ランニング", "健康", "公園"],
    },
    {
        "date": "2026-03-07",
        "title": "Cypherクエリが思ったより楽しい",
        "mood": "great",
        "content": (
            "Neo4jのCypherをちゃんと勉強した。\n\n"
            "グラフ探索のクエリがSQLと全然違う発想で新鮮。"
            "`MATCH (a)-[:TAGGED]->(t)<-[:TAGGED]-(b)` みたいにパターンで書くのが直感的で好き。\n\n"
            "関連エントリを取得する機能を実装できた。"
            "タグを共有しているエントリを辿れるのがグラフDBっぽくて気に入っている。"
        ),
        "tags": ["プログラミング", "neo4j", "学習"],
    },
    {
        "date": "2026-03-09",
        "title": "読書：「Clean Architecture」読了",
        "mood": "good",
        "content": (
            "ずっと積んでいたClean Architectureをやっと読み終えた。\n\n"
            "依存関係のルールと、ユースケース層をフレームワークから独立させる考え方が腑に落ちた。"
            "今作っている日記アプリに全部適用するのは大げさだけど、"
            "ルーターとDBアクセスの分離あたりは意識してみようと思う。\n\n"
            "次はDDD本を読む予定。"
        ),
        "tags": ["読書", "設計", "学習"],
    },
    {
        "date": "2026-03-10",
        "title": "雨の日の在宅ワーク",
        "mood": "neutral",
        "content": (
            "一日中雨だった。外に出る気にならず、ひたすら家で作業した。\n\n"
            "集中できた反面、体を動かしていないので夕方から少し頭が重い。"
            "こういう日はポモドーロタイマーを使うと気分が切り替わっていい感じ。\n\n"
            "夜はお気に入りのラーメン屋をデリバリーで頼んだ。"
        ),
        "tags": ["在宅", "日常"],
    },
    {
        "date": "2026-03-12",
        "title": "10kmランニング達成",
        "mood": "great",
        "content": (
            "今週3回目のランニング。今日は思い切って10km走ってみた。\n\n"
            "後半の7km以降がきつかったけど、なんとか完走。"
            "タイムは1時間5分くらい。まずまず。\n\n"
            "続けていると確実に体が変わる感覚がある。"
            "来月はハーフマラソンにエントリーしてみようかな。"
        ),
        "tags": ["ランニング", "健康"],
    },
    {
        "date": "2026-03-14",
        "title": "個人開発の進捗まとめ",
        "mood": "good",
        "content": (
            "2週間で結構進んだ。フロント・バック・DBが全部動いている状態になった。\n\n"
            "今後やりたいこと:\n"
            "- タグのグラフ可視化\n"
            "- 全文検索の精度改善\n"
            "- モバイル対応\n\n"
            "グラフDBを実際に使ってみて、関連データを辿る柔軟さがRDBとは全然違うと実感した。"
            "次は可視化ライブラリ（vis.jsあたり）を試してみたい。"
        ),
        "tags": ["プログラミング", "個人開発", "振り返り"],
    },
    {
        "date": "2026-03-15",
        "title": "友人と花見の下見",
        "mood": "good",
        "content": (
            "来週の花見に備えて、友人と公園の下見に行った。\n\n"
            "桜は7〜8分咲きといったところ。来週末がちょうどピークになりそう。"
            "ベンチの場所と、お弁当持ち込みOKかも確認した。準備万端。\n\n"
            "帰りにカフェに寄って、今年やりたいことリストを2人で話し合った。"
            "ランニング仲間を増やせそうで楽しみ。"
        ),
        "tags": ["日常", "公園", "友人"],
    },
    {
        "date": "2026-03-16",
        "title": "設計の本を読み返した",
        "mood": "neutral",
        "content": (
            "Clean Architectureの気になっていた箇所を読み返した。\n\n"
            "エンティティとユースケースの分離がいまいちピンときていなかったけど、"
            "具体的なコード例を見ながら整理したら理解できた気がする。\n\n"
            "個人開発のコードに少しずつ反映させていく。"
            "読書メモをobsidianに整理した。"
        ),
        "tags": ["読書", "設計", "学習"],
    },
]


def seed():
    with driver.session() as session:
        # データが既にあればスキップ（compose up の二回目以降で再投入しない）
        existing = session.run("MATCH (e:Entry) RETURN count(e) AS n").single()["n"]
        if existing > 0:
            print(f"データが既に存在します ({existing} 件)。スキップします。")
            driver.close()
            return

        # 制約を作成
        session.run(
            "CREATE CONSTRAINT entry_id IF NOT EXISTS FOR (e:Entry) REQUIRE e.id IS UNIQUE"
        )
        session.run(
            "CREATE CONSTRAINT tag_name IF NOT EXISTS FOR (t:Tag) REQUIRE t.name IS UNIQUE"
        )

        for entry in ENTRIES:
            entry_id = str(uuid.uuid4())
            created_at = datetime.now().isoformat()

            session.run(
                """
                CREATE (e:Entry {
                    id: $id, title: $title, content: $content,
                    mood: $mood, date: $date, createdAt: $createdAt
                })
                """,
                id=entry_id,
                title=entry["title"],
                content=entry["content"],
                mood=entry["mood"],
                date=entry["date"],
                createdAt=created_at,
            )

            if entry["tags"]:
                session.run(
                    """
                    MATCH (e:Entry {id: $id})
                    UNWIND $tags AS tag_name
                    MERGE (t:Tag {name: tag_name})
                    MERGE (e)-[:TAGGED]->(t)
                    """,
                    id=entry_id,
                    tags=entry["tags"],
                )

            print(f"  ✓ {entry['date']}  {entry['title']}")

        # 確認
        count = session.run("MATCH (e:Entry) RETURN count(e) AS n").single()["n"]
        tags = session.run("MATCH (t:Tag) RETURN count(t) AS n").single()["n"]
        print(f"\n完了: エントリ {count} 件、タグ {tags} 件を投入しました")

    driver.close()


if __name__ == "__main__":
    seed()
