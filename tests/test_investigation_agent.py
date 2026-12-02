
from tools.incident_reader import read_incident
from tools.log_reader import read_logs
from tools.metrics_reader import read_metrics
from tools.runbook_reader import read_runbook

from retrievers.hybrid_retriever import hybrid_search

from agents.investigation_agent import generate_investigation


def test_investigation_agent():

    print("\nCOLLECTING EVIDENCE")

    evidence = {}

    evidence["incident"] = read_incident("INC-1001")

    evidence["logs"] = read_logs("payment_api.log")

    evidence["metrics"] = read_metrics(
        "payment_api_metrics.txt"
    )

    evidence["runbook"] = read_runbook(
        "payment_database_runbook.txt"
    )

    incident_text = evidence["incident"]["raw_text"]

    log_text = evidence["logs"]["raw_logs"]

    retrieval_query = f"{incident_text}\n{log_text}"

    evidence["historical_incidents"] = hybrid_search(
        query=retrieval_query,
        top_k=3
    )

    print("Evidence collection completed.")

    print("\nGENERATING INVESTIGATION USING QWEN3")

    result = generate_investigation(evidence)

    print("\n========== INVESTIGATION REPORT ==========")

    print("\nHYPOTHESIS:")
    print(result["hypothesis"])

    print("\nSUPPORTING EVIDENCE:")

    for item in result["supporting_evidence"]:
        print(
            f"- [{item['source']}] {item['observation']}"
        )

    print("\nCONTRADICTORY EVIDENCE:")

    for item in result["contradictory_evidence"]:
        print(
            f"- [{item['source']}] {item['observation']}"
        )

    print("\nALTERNATIVE HYPOTHESES:")

    for item in result["alternative_hypotheses"]:
        print("-", item)

    print("\nRECOMMENDED CHECKS:")

    for item in result["recommended_checks"]:
        print("-", item)

    print("\nUNCERTAINTY:")
    print(result["uncertainty"])


if __name__ == "__main__":
    test_investigation_agent()
