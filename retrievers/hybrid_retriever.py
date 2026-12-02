
from retrievers.bm25_retriever import (
    search_historical_incidents as bm25_search
)

from retrievers.embedding_retriever import (
    search_historical_incidents as embedding_search
)


def hybrid_search(
    query: str,
    top_k: int = 3,
    fetch_k: int = 10,
    rank_constant: int = 60
) -> list:
    """
    Combine BM25 and embedding retrieval using
    Reciprocal Rank Fusion (RRF).
    """

    if not query.strip():
        raise ValueError("Search query cannot be empty")

    if top_k < 1 or fetch_k < 1:
        raise ValueError("top_k and fetch_k must be positive")

    if rank_constant < 1:
        raise ValueError("rank_constant must be positive")

    # Retrieve candidates from both systems
    bm25_results = bm25_search(
        query=query,
        top_k=fetch_k
    )

    embedding_results = embedding_search(
        query=query,
        top_k=fetch_k
    )

    # Store combined ranking information
    combined_results = {}

    # Add BM25 rankings
    for rank, result in enumerate(bm25_results, start=1):

        filename = result["filename"]

        if filename not in combined_results:
            combined_results[filename] = {
                "filename": filename,
                "raw_text": result["raw_text"],
                "rrf_score": 0.0,
                "bm25_rank": None,
                "embedding_rank": None
            }

        combined_results[filename]["bm25_rank"] = rank

        combined_results[filename]["rrf_score"] += (
            1 / (rank_constant + rank)
        )

    # Add embedding rankings
    for rank, result in enumerate(embedding_results, start=1):

        filename = result["filename"]

        if filename not in combined_results:
            combined_results[filename] = {
                "filename": filename,
                "raw_text": result["raw_text"],
                "rrf_score": 0.0,
                "bm25_rank": None,
                "embedding_rank": None
            }

        combined_results[filename]["embedding_rank"] = rank

        combined_results[filename]["rrf_score"] += (
            1 / (rank_constant + rank)
        )

    # Sort by combined RRF score
    results = sorted(
        combined_results.values(),
        key=lambda item: item["rrf_score"],
        reverse=True
    )

    for result in results:
        result["rrf_score"] = round(
            result["rrf_score"], 6
        )

    return results[:top_k]
