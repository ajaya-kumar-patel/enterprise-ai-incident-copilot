
from retrievers.embedding_retriever import (
    search_historical_incidents,
    generate_embedding
)

query = "Payment API database connection timeout"

# Test embedding generation
embedding = generate_embedding(query)

print("Embedding Test")
print("Vector dimensions:", len(embedding))
print("First 5 values:", embedding[:5])

# Test semantic retrieval
results = search_historical_incidents(
    query=query,
    top_k=3
)

print("\nSemantic Search Query:", query)
print("\nEmbedding Search Results:")

for index, result in enumerate(results, start=1):
    print(f"\nRank: {index}")
    print("Filename:", result["filename"])
    print("Cosine Similarity:", result["score"])
    print("\nIncident Details:")
    print(result["raw_text"])
    print("-" * 60)
