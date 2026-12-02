
from pathlib import Path

import numpy as np
import requests


PROJECT_ROOT = Path(__file__).resolve().parent.parent

HISTORICAL_DIR = (
    PROJECT_ROOT / "data" / "incidents" / "historical"
)

OLLAMA_EMBED_URL = "http://localhost:11434/api/embed"
EMBEDDING_MODEL = "nomic-embed-text"


def generate_embedding(text: str) -> list:
    """Generate an embedding using the local Ollama model."""

    response = requests.post(
        OLLAMA_EMBED_URL,
        json={
            "model": EMBEDDING_MODEL,
            "input": text
        },
        timeout=120
    )

    response.raise_for_status()

    return response.json()["embeddings"][0]


def cosine_similarity(vector_a: list, vector_b: list) -> float:
    """Calculate cosine similarity between two vectors."""

    a = np.array(vector_a)
    b = np.array(vector_b)

    denominator = np.linalg.norm(a) * np.linalg.norm(b)

    if denominator == 0:
        return 0.0

    return float(np.dot(a, b) / denominator)


def search_historical_incidents(
    query: str,
    top_k: int = 3
) -> list:
    """Search historical incidents using embedding similarity."""

    if not query.strip():
        raise ValueError("Search query cannot be empty")

    if top_k < 1:
        raise ValueError("top_k must be at least 1")

    # Generate query embedding
    query_embedding = generate_embedding(query)

    results = []

    # Read and embed historical incidents
    for file_path in sorted(HISTORICAL_DIR.glob("*.txt")):

        with file_path.open("r", encoding="utf-8") as file:
            incident_text = file.read()

        incident_embedding = generate_embedding(incident_text)

        score = cosine_similarity(
            query_embedding,
            incident_embedding
        )

        results.append({
            "filename": file_path.name,
            "score": round(score, 4),
            "raw_text": incident_text
        })

    # Highest similarity first
    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]
