
from pathlib import Path
import re

from rank_bm25 import BM25Okapi


PROJECT_ROOT = Path(__file__).resolve().parent.parent

HISTORICAL_DIR = (
    PROJECT_ROOT / "data" / "incidents" / "historical"
)


def tokenize(text: str) -> list:
    """Convert text into lowercase tokens."""
    return re.findall(r"\b[a-z0-9]+\b", text.lower())


def search_historical_incidents(
    query: str,
    top_k: int = 3
) -> list:
    """
    Search historical incidents using BM25 ranking.
    """

    if not query.strip():
        raise ValueError("Search query cannot be empty")

    if top_k < 1:
        raise ValueError("top_k must be at least 1")

    documents = []
    filenames = []
    raw_texts = []

    # Load historical incidents
    for file_path in sorted(HISTORICAL_DIR.glob("*.txt")):

        with file_path.open("r", encoding="utf-8") as file:
            incident_text = file.read()

        documents.append(tokenize(incident_text))
        filenames.append(file_path.name)
        raw_texts.append(incident_text)

    if not documents:
        return []

    # Build BM25 index
    bm25 = BM25Okapi(documents)

    # Tokenize user query
    query_tokens = tokenize(query)

    # Calculate relevance scores
    scores = bm25.get_scores(query_tokens)

    # Rank documents by score
    ranked_indices = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )

    results = []

    for index in ranked_indices[:top_k]:
        results.append({
            "filename": filenames[index],
            "score": round(float(scores[index]), 4),
            "raw_text": raw_texts[index]
        })

    return results
