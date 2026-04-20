from dataclasses import dataclass
from os import getenv


@dataclass(frozen=True)
class RagConfig:
    qdrant_host: str
    qdrant_port: int
    qdrant_collection: str
    ollama_url: str
    ollama_chat_model: str
    ollama_embed_model: str
    semantic_weight: float
    lexical_weight: float


def load_config() -> RagConfig:
    return RagConfig(
        qdrant_host=getenv("QDRANT_HOST", "localhost"),
        qdrant_port=int(getenv("QDRANT_PORT", "6333")),
        qdrant_collection=getenv("QDRANT_COLLECTION", "nutricheck_guidelines"),
        ollama_url=getenv("OLLAMA_URL", "http://localhost:11434"),
        ollama_chat_model=getenv("OLLAMA_CHAT_MODEL", "llama3:latest"),
        ollama_embed_model=getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text"),
        semantic_weight=float(getenv("RAG_SEMANTIC_WEIGHT", "0.65")),
        lexical_weight=float(getenv("RAG_LEXICAL_WEIGHT", "0.35")),
    )
