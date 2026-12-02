
from retrievers.hybrid_retriever import hybrid_search


query = "Payment API database connection timeout"

results = hybrid_search(
    query=query,
    top_k=3,
    fetch_k=10
)

print("Hybrid Search Query:", query)
print("\nHybrid Retrieval Results:")

for index, result in enumerate(results, start=1):

    print(f"\nRank: {index}")
    print("Filename:", result["filename"])
    print("RRF Score:", result["rrf_score"])
    print("BM25 Rank:", result["bm25_rank"])
    print("Embedding Rank:", result["embedding_rank"])

    print("\nIncident Details:")
    print(result["raw_text"])

    print("-" * 60)
