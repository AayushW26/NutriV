from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

from services.rag_api.config import load_config


def get_client() -> QdrantClient:
    config = load_config()
    return QdrantClient(host=config.qdrant_host, port=config.qdrant_port)


def ensure_collection(vector_size: int) -> None:
    config = load_config()
    client = get_client()
    collections = client.get_collections().collections
    existing = {col.name for col in collections}
    if config.qdrant_collection in existing:
        return
    client.create_collection(
        collection_name=config.qdrant_collection,
        vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
    )
