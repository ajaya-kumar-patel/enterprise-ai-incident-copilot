
from retrievers.bm25_retriever import (
    search_historical_incidents
)

query = "Payment API database connection timeout"

results = search_historical_incidents(
    query=query,
    top_k=3
)

print("Search Query:", query)
print("\nBM25 Search Results:")

for index, result in enumerate(results, start=1):
    print(f"\nRank: {index}")
    print("Filename:", result["filename"])
    print("BM25 Score:", result["score"])
    print("\nIncident Details:")
    print(result["raw_text"])
    print("-" * 60)
