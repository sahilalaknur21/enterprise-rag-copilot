import gzip
import json
from pathlib import Path
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

COLLECTION = "documents"
VECTOR_SIZE = 1536


def main() -> None:
    client = QdrantClient(url="http://127.0.0.1:6333", timeout=60, check_compatibility=False)
    existing = [c.name for c in client.get_collections().collections]
    if COLLECTION in existing and client.count(COLLECTION).count > 0:
        print(f"Qdrant collection '{COLLECTION}' already populated.")
        return

    if COLLECTION not in existing:
        client.create_collection(
            collection_name=COLLECTION,
            vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
        )

    parts = sorted(Path("seed").glob("qdrant_part_*.json.gz"))
    total = 0
    for part in parts:
        with gzip.open(part, "rt", encoding="utf-8") as f:
            items = json.load(f)
        for i in range(0, len(items), 100):
            batch = [
                PointStruct(id=p["id"], vector=p["vector"], payload=p["payload"])
                for p in items[i : i + 100]
            ]
            client.upsert(collection_name=COLLECTION, points=batch)
            total += len(batch)
    print(f"Restored {total} vectors into Qdrant collection '{COLLECTION}'.")


if __name__ == "__main__":
    main()
