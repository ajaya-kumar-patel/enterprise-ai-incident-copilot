
from tools.incident_reader import read_incident
from tools.log_reader import read_logs
from tools.metrics_reader import read_metrics
from tools.runbook_reader import read_runbook

from retrievers.hybrid_retriever import hybrid_search

from agents.investigation_pipeline import (
    run_investigation_pipeline
)


def test_investigation_pipeline():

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

    retrieval_query = (
        evidence["incident"]["raw_text"]
        + "\n"
        + "\n".join(evidence["logs"]["raw_logs"])
    )

    evidence["historical_incidents"] = hybrid_search(
        query=retrieval_query,
        top_k=3
    )

    print("Evidence collection completed.")

    print("\nRUNNING INVESTIGATION PIPELINE")

    result = run_investigation_pipeline(evidence)

    print("\n========== FINAL INVESTIGATION REPORT ==========")

    print("\nHYPOTHESIS:")

    if result["investigation"]:

        print(result["investigation"]["hypothesis"])

        print("\nSUPPORTING SOURCES:")

        for source in result["confidence_assessment"]["supporting_sources"]:
            print("-", source)

    print("\nEVIDENCE VALIDATION:")
    print(result["evidence_validation"])

    print("\nGROUNDING VERIFICATION:")
    grounding = result["grounding_verification"]

    print("Verification passed:", grounding["passed"])

    print("Supported observations:", grounding["supported"])

    print(
        "Partially supported observations:",
        grounding["partially_supported"]
    )

    print("Unsupported observations:", grounding["unsupported"])

    print(
        "Verified sources:",
        grounding["verified_supporting_sources"]
    )

    print("\nCROSS-SOURCE VERIFICATION:")
    cross_source = result["cross_source_verification"]
    
    print("Check performed:", cross_source["check_performed"])
    print("Observed value:", cross_source.get("observed_value"))
    print("Documented threshold:", cross_source.get("threshold"))
    print("Comparison:", cross_source.get("comparison"))
    print("Verified:", cross_source.get("verified"))
    print("Reason:", cross_source["reason"])

    for field, items in grounding["results"].items():
        print(f"\n{field.upper()}:")

        for item in items:

            print("\nSource:", item["source"])

            print(
                "Evidence quote:",
                item.get("evidence_quote", "MISSING")
            )

            print("Observation:", item["observation"])

            print(
                "Verification:",
                item["verification"]["status"]
            )

            print(
                "Coverage:",
                item["verification"]["coverage"]
            )

            print(
                "Quote verified:",
                item["verification"].get("quote_verified")
            )

            print(
                "Quote reason:",
                item["verification"].get("quote_reason")
            )

    print("\nCONFIDENCE ASSESSMENT:")
    print(result["confidence_assessment"])

    print("\nINVESTIGATION STATUS:")
    print(result["investigation_status"])

    print("\nHUMAN REVIEW REQUIRED:")
    print(result["human_review_required"])


    print("\nVERIFIED CROSS-SOURCE FINDINGS:")
    for finding in result["cross_source_findings"]:

        print("Finding:", finding["finding"])

        print("Observed value:", finding["observed_value"])

        print("Threshold:", finding["threshold"])

        print("Sources:", finding["evidence_sources"])

        print("Verified:", finding["verified"])


if __name__ == "__main__":
    test_investigation_pipeline()
