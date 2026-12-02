
from tools.historical_incident_search import (
    search_historical_incidents
)


# Search for similar historical incidents
query = "Payment API database connection timeout"

results = search_historical_incidents(
    query=query,
    top_k=3
)


print("Search Query:", query)

print("\nHistorical Incident Search Results:")

for index, result in enumerate(results, start=1):

    print(f"\nRank: {index}")

    print("Filename:", result["filename"])

    print("Score:", result["score"])

    print("Matched Words:", result["matched_words"])

    print("\nIncident Details:")
    print(result["raw_text"])

    print("-" * 60)
