
import json
from pathlib import Path

from tools.historical_incident_search import (
    search_historical_incidents as keyword_search
)

from retrievers.bm25_retriever import (
    search_historical_incidents as bm25_search
)

from retrievers.embedding_retriever import (
    search_historical_incidents as embedding_search
)

from retrievers.hybrid_retriever import hybrid_search


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = (
    PROJECT_ROOT / "evaluation" / "retrieval_queries.json"
)

K = 3


def precision_at_k(retrieved, relevant, k):
    return sum(
        item in relevant for item in retrieved[:k]
    ) / k


def recall_at_k(retrieved, relevant, k):
    if not relevant:
        return 0.0

    return sum(
        item in relevant for item in retrieved[:k]
    ) / len(relevant)


def hit_rate_at_k(retrieved, relevant, k):
    return float(
        any(item in relevant for item in retrieved[:k])
    )


def reciprocal_rank(retrieved, relevant):
    for rank, item in enumerate(retrieved, start=1):
        if item in relevant:
            return 1 / rank

    return 0.0


RETRIEVERS = {
    "Keyword": keyword_search,
    "BM25": bm25_search,
    "Embeddings": embedding_search,
    "Hybrid": hybrid_search
}


def evaluate_system(retriever, dataset):

    metrics = {
        "precision": [],
        "recall": [],
        "hit_rate": [],
        "mrr": []
    }

    for sample in dataset:

        query = sample["query"]
        relevant = set(sample["relevant_incidents"])

        results = retriever(
            query=query,
            top_k=K
        )

        retrieved = [
            result["filename"] for result in results
        ]

        metrics["precision"].append(
            precision_at_k(retrieved, relevant, K)
        )

        metrics["recall"].append(
            recall_at_k(retrieved, relevant, K)
        )

        metrics["hit_rate"].append(
            hit_rate_at_k(retrieved, relevant, K)
        )

        metrics["mrr"].append(
            reciprocal_rank(retrieved, relevant)
        )

    return {
        metric: sum(values) / len(values)
        for metric, values in metrics.items()
    }


def main():

    with DATASET_PATH.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    print("RETRIEVER COMPARISON")
    print("=" * 75)

    print(
        f"{'System':<15}"
        f"{'Precision@3':<15}"
        f"{'Recall@3':<15}"
        f"{'Hit Rate@3':<15}"
        f"{'MRR':<15}"
    )

    print("-" * 75)
    
    for name, retriever in RETRIEVERS.items():

        scores = evaluate_system(retriever, dataset)

        print(
            f"{name:<15}"
            f"{scores['precision']:<15.4f}"
            f"{scores['recall']:<15.4f}"
            f"{scores['hit_rate']:<15.4f}"
            f"{scores['mrr']:<15.4f}"
        )

        print("\nDetailed rankings:")

        for sample in dataset:

            results = retriever(
                query=sample["query"],
                top_k=K
            )

            retrieved = [
                result["filename"] for result in results
            ]

            print(f"\nQuery: {sample['query']}")
            print("Ranked:", retrieved)
            print("Relevant:", sample["relevant_incidents"])




if __name__ == "__main__":
    main()
