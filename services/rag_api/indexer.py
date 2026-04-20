from dataclasses import dataclass
from typing import Iterable
from uuid import uuid4

from qdrant_client.models import PointStruct

from services.rag_api.config import load_config
from services.rag_api.ollama_client import embed_text
from services.rag_api.qdrant_store import ensure_collection, get_client


@dataclass(frozen=True)
class DocumentChunk:
    source: str
    content: str


def chunk_documents(docs: Iterable[DocumentChunk]) -> list[DocumentChunk]:
    chunks: list[DocumentChunk] = []
    for doc in docs:
        text = doc.content.strip()
        if not text:
            continue
        chunk_size = 800
        overlap = 120
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunk_text = text[start:end]
            chunks.append(DocumentChunk(source=doc.source, content=chunk_text))
            start = end - overlap
            if start < 0:
                start = 0
            if end == len(text):
                break
    return chunks


def index_documents(docs: Iterable[DocumentChunk]) -> int:
    chunks = chunk_documents(docs)
    if not chunks:
        return 0

    rows = []
    for chunk in chunks:
        embedding = embed_text(chunk.content)
        if not embedding:
            continue
        rows.append(
            PointStruct(
                id=str(uuid4()),
                vector=embedding,
                payload={
                    "source": chunk.source,
                    "content": chunk.content,
                },
            )
        )

    if not rows:
        return 0
    ensure_collection(vector_size=len(rows[0].vector))
    client = get_client()
    client.upsert(collection_name=load_config().qdrant_collection, points=rows)
    return len(rows)
