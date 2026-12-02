
from pathlib import Path
import re


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Historical incidents directory
HISTORICAL_DIR = (
    PROJECT_ROOT / "data" / "incidents" / "historical"
)


def tokenize(text: str) -> set:
    """
    Convert text into a set of lowercase words.
    """

    words = re.findall(r"\b[a-z0-9]+\b", text.lower())

    return set(words)


def search_historical_incidents(
    query: str,
    top_k: int = 3
) -> list:
    """
    Search historical incidents using keyword overlap.

    Args:
        query: Search query.
        top_k: Maximum number of results.

    Returns:
        Ranked list of matching historical incidents.
    """

    # Validate input
    if not query.strip():
        raise ValueError("Search query cannot be empty")

    if top_k < 1:
        raise ValueError("top_k must be at least 1")

    # Convert query into keywords
    query_words = tokenize(query)

    results = []

    # Read all historical incident files
    for file_path in HISTORICAL_DIR.glob("*.txt"):

        with file_path.open("r", encoding="utf-8") as file:
            incident_text = file.read()

        # Convert incident text into keywords
        incident_words = tokenize(incident_text)

        # Find matching keywords
        matched_words = query_words.intersection(
            incident_words
        )

        # Calculate keyword overlap score
        score = len(matched_words) / len(query_words)

        # Store search result
        results.append({
            "filename": file_path.name,
            "score": round(score, 4),
            "matched_words": sorted(matched_words),
            "raw_text": incident_text
        })

    # Sort results by score (highest first)
    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    # Return top K results
    return results[:top_k]
