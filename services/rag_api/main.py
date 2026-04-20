from typing import List, Optional

from fastapi import FastAPI
from pydantic import BaseModel, Field

from services.rag_api.ollama_client import chat_with_context
from services.rag_api.retrieval import hybrid_retrieve

app = FastAPI(title="Nutricheck RAG API", version="0.1.0")


class RAGQuery(BaseModel):
    question: str
    user_id: Optional[str] = None
    context: Optional[str] = None
    top_k: int = Field(default=5, ge=1, le=15)


class Citation(BaseModel):
    source: str
    snippet: str


class RAGResponse(BaseModel):
    answer: str
    citations: List[Citation]


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/rag/query", response_model=RAGResponse)
def rag_query(payload: RAGQuery) -> RAGResponse:
    results = []
    try:
        results = hybrid_retrieve(payload.question, payload.top_k)
    except Exception:
        results = []

    if results:
        context_snippets = "\n\n".join(
            f"Source: {result.source}\n{result.snippet}" for result in results
        )

        prompt = (
            "You are NutriBot, a nutrition assistant aligned to Indian dietary guidelines. "
            "Answer strictly using the provided sources. If sources do not contain the answer, "
            "say you do not have enough evidence.\n\n"
            f"User question: {payload.question}\n\n"
            f"User context: {payload.context or 'none'}\n\n"
            f"Sources:\n{context_snippets}\n"
        )
        try:
            answer = chat_with_context(prompt).strip() or "I do not have enough evidence to answer that yet."
        except Exception:
            answer = "I found relevant references, but could not generate a final response from the local model right now."
        citations = [Citation(source=result.source, snippet=result.snippet) for result in results]
        return RAGResponse(answer=answer, citations=citations)

    prompt = (
        "You are NutriBot, a practical nutrition assistant. "
        "Give concise, actionable advice using common nutrition knowledge and mention uncertainty when needed.\n\n"
        f"User question: {payload.question}\n"
        f"User context: {payload.context or 'none'}\n"
    )
    try:
        answer = chat_with_context(prompt).strip() or "I could not generate an answer right now."
    except Exception:
        answer = "The local Ollama model is currently unavailable. Please verify the model is installed and running."
    return RAGResponse(answer=answer, citations=[])
