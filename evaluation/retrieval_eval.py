
import json
from pathlib import Path

from retrievers.hybrid_retriever import hybrid_search


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = (
    PROJECT_ROOT / "evaluation" / "retrieval_queries.json"
)


def precision_at_k(retrieved, relevant, k):
    retrieved_k = retrieved[:k]

    if not retrieved_k:
        return 0.0

    relevant_count = sum(
        1 for item in retrieved_k if item in relevant
    )

    return relevant_count / k


def recall_at_k(retrieved, relevant, k):
    if not relevant:
        return 0.0

    retrieved_k = retrieved[:k]

    relevant_count = sum(
        1 for item in retrieved_k if item in relevant
    )

    return relevant_count / len(relevant)


def hit_rate_at_k(retrieved, relevant, k):
    retrieved_k = retrieved[:k]

    return int(
        any(item in relevant for item in retrieved_k)
    )


def reciprocal_rank(retrieved, relevant):
    for rank, item in enumerate(retrieved, start=1):

        if item in relevant:
            return 1 / rank

    return 0.0


def evaluate_retrieval(k=3):

    with DATASET_PATH.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    total_precision = 0
    total_recall = 0
    total_hit_rate = 0
    total_rr = 0

    print("HYBRID RETRIEVAL EVALUATION")
    print("=" * 60)

    for index, sample in enumerate(dataset, start=1):

        query = sample["query"]
        relevant = set(sample["relevant_incidents"])

        results = hybrid_search(
            query=query,
            top_k=k,
            fetch_k=10
        )

        retrieved = [
            result["filename"] for result in results
        ]

        precision = precision_at_k(
            retrieved, relevant, k
        )

        recall = recall_at_k(
            retrieved, relevant, k
        )

        hit_rate = hit_rate_at_k(
            retrieved, relevant, k
        )

        rr = reciprocal_rank(
            retrieved, relevant
        )

        total_precision += precision
        total_recall += recall
        total_hit_rate += hit_rate
        total_rr += rr

        print(f"\nQuery {index}: {query}")
        print("Retrieved:", retrieved)
        print("Relevant:", sorted(relevant))
        print(f"Precision@{k}: {precision:.4f}")
        print(f"Recall@{k}: {recall:.4f}")
        print(f"Hit Rate@{k}: {hit_rate:.4f}")
        print(f"Reciprocal Rank: {rr:.4f}")

    count = len(dataset)

    if count == 0:
        raise ValueError("Evaluation dataset is empty")

    print("\n" + "=" * 60)
    print("FINAL EVALUATION RESULTS")
    print("=" * 60)

    print(
        f"Mean Precision@{k}: "
        f"{total_precision / count:.4f}"
    )

    print(
        f"Mean Recall@{k}: "
        f"{total_recall / count:.4f}"
    )

    print(
        f"Mean Hit Rate@{k}: "
        f"{total_hit_rate / count:.4f}"
    )

    print(
        f"Mean Reciprocal Rank: "
        f"{total_rr / count:.4f}"
    )


if __name__ == "__main__":
    evaluate_retrieval(k=3)
