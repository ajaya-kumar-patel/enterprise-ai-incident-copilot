
from tools.metrics_reader import read_metrics
from tools.runbook_reader import read_runbook

from guardrails.evidence_grounding import (
    get_source_text,
    verify_evidence_quote,
    verify_observation
)


def test_metric_grounding():

    evidence = {
        "metrics": read_metrics(
            "payment_api_metrics.txt"
        )
    }

    metric_text = get_source_text(
        evidence,
        "metrics"
    )

    print("\nMETRIC SOURCE TEXT:")
    print(metric_text)

    runbook = read_runbook(
        "payment_database_runbook.txt"
    )
    print("\nRUNBOOK CONTENT:")
    print(runbook["raw_text"])


    print("\nTEST 1: CPU METRIC")

    quote_result = verify_evidence_quote(
        "cpu_utilization: 95.0",
        metric_text
    )

    claim_result = verify_observation(
        "CPU utilization was at 95%",
        metric_text
    )

    print("Quote:", quote_result)
    print("Claim:", claim_result)

    assert quote_result["verified"] is True
    assert claim_result["status"] == "SUPPORTED"

    print("\nTEST 2: DATABASE POOL METRIC")


    quote_result = verify_evidence_quote(
        "database_connection_pool: 98.0",
        metric_text
    )

    claim_result = verify_observation(
        "Database connection pool utilization was 98%",
        metric_text
    )

    print("Quote:", quote_result)
    print("Claim:", claim_result)

    assert quote_result["verified"] is True
    assert claim_result["status"] == "SUPPORTED"

    print("\nTEST 3: INCORRECT NUMERIC CLAIM")

    claim_result = verify_observation(
        "CPU utilization was at 20%",
        metric_text
    )

    print("Claim:", claim_result)

    assert claim_result["status"] == "UNSUPPORTED"

    print("\nALL METRIC GROUNDING TESTS PASSED")


if __name__ == "__main__":
    test_metric_grounding()
