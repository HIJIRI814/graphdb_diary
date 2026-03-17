# Graph DB 環境構築 (Neo4j + Gremlin Server)

## ディレクトリ構成

```
graphdb/
├── docker-compose.yml
├── gremlin/
│   ├── conf/
│   │   ├── gremlin-server.yaml      # Gremlin Server メイン設定
│   │   └── tinkergraph.properties   # TinkerGraph 設定
│   └── scripts/
│       └── empty-sample.groovy      # 起動時初期化スクリプト
└── README.md
```

## 起動方法

```bash
# フォルダに移動
cd graphdb

# バックグラウンドで起動
docker compose up -d

# ログ確認
docker compose logs -f

# 停止
docker compose down

# データも含めて完全削除
docker compose down -v
```

## 接続情報

### Neo4j
| 項目 | 値 |
|------|-----|
| Browser UI | http://localhost:7474 |
| Bolt URL | bolt://localhost:7687 |
| ユーザー名 | neo4j |
| パスワード | password123 |

### Gremlin Server (TinkerPop)
| 項目 | 値 |
|------|-----|
| WebSocket URL | ws://localhost:8182/gremlin |
| HTTP URL | http://localhost:8182 |

## 接続サンプル

### Neo4j (Cypher)
Neo4j Browser (http://localhost:7474) にアクセスして以下を実行：

```cypher
-- ノード作成
CREATE (n:Person {name: "Alice", age: 30}) RETURN n;

-- 関係作成
CREATE (a:Person {name: "Alice"})-[:KNOWS]->(b:Person {name: "Bob"}) RETURN a, b;

-- 全ノード取得
MATCH (n) RETURN n LIMIT 10;
```

### Gremlin (Python)
```bash
pip install gremlinpython
```

```python
from gremlin_python.driver import client, serializer

c = client.Client(
    "ws://localhost:8182/gremlin",
    "g",
    message_serializer=serializer.GraphSONSerializersV3d0()
)

# 頂点追加
result = c.submit("g.addV('person').property('name','Alice').next()").all().result()
print(result)

# 全頂点取得
result = c.submit("g.V().valueMap(true).toList()").all().result()
print(result)

c.close()
```

### Gremlin (Python - driver-remote)
```python
from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.process.anonymous_traversal import traversal

conn = DriverRemoteConnection("ws://localhost:8182/gremlin", "g")
g = traversal().with_(conn)

# 頂点追加
v = g.addV("person").property("name", "Alice").next()
print(v)

conn.close()
```

## パスワード変更

`docker-compose.yml` の環境変数を編集してください：

```yaml
NEO4J_AUTH: neo4j/<新しいパスワード>
```

## バージョン
- Neo4j: 5.18 Community Edition
- Apache TinkerPop / Gremlin Server: 3.7.2
