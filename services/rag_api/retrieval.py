from dataclasses import dataclass

from services.rag_api.config import load_config
from services.rag_api.ollama_client import embed_text
from services.rag_api.qdrant_store import get_client


@dataclass(frozen=True)
class RetrievalResult:
    source: str
    snippet: str
    score: float


def hybrid_retrieve(query: str, top_k: int) -> list[RetrievalResult]:
    config = load_config()
    embedding = embed_text(query)
    if not embedding:
        return []

    client = get_client()
    hits = client.search(
        collection_name=config.qdrant_collection,
        query_vector=embedding,
        limit=max(top_k, 10),
        with_payload=True,
    )

    query_tokens = {token for token in query.lower().split() if token}
    results = []
    for hit in hits:
        payload = hit.payload or {}
        content = payload.get("content", "")
        source = payload.get("source", "unknown")
        lexical_score = 0.0
        if query_tokens and content:
            content_lower = content.lower()
            matches = sum(1 for token in query_tokens if token in content_lower)
            lexical_score = matches / max(1, len(query_tokens))

        combined = (hit.score * config.semantic_weight) + (lexical_score * config.lexical_weight)
        snippet = (content[:360] + "...") if len(content) > 360 else content
        results.append(RetrievalResult(source=source, snippet=snippet, score=combined))

    results.sort(key=lambda item: item.score, reverse=True)
    return results[:top_k]
