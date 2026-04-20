import requests

from services.rag_api.config import load_config


def embed_text(text: str) -> list[float]:
    config = load_config()
    url = f"{config.ollama_url}/api/embeddings"
    payload = {"model": config.ollama_embed_model, "prompt": text}
    response = requests.post(url, json=payload, timeout=60)
    response.raise_for_status()
    data = response.json()
    return data.get("embedding", [])


def chat_with_context(prompt: str) -> str:
    config = load_config()
    url = f"{config.ollama_url}/api/generate"
    payload = {
        "model": config.ollama_chat_model,
        "prompt": prompt,
        "stream": False,
    }
    response = requests.post(url, json=payload, timeout=120)
    response.raise_for_status()
    data = response.json()
    return data.get("response", "")
