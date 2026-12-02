
from tools.incident_reader import read_incident
from tools.log_reader import read_logs
from tools.metrics_reader import read_metrics

from guardrails.evidence_grounding import (
    verify_observation,
    verify_investigation
)


def test_evidence_grounding():

    print("\nCOLLECTING TEST EVIDENCE")

    evidence = {
        "incident": read_incident("INC-1001"),
        "logs": read_logs("payment_api.log"),
        "metrics": read_metrics("payment_api_metrics.txt"),
        "runbook": {},
        "historical_incidents": []
    }

    # Test 1: Supported log observation
    print("\nTEST 1: SUPPORTED LOG OBSERVATION")

    log_text = "\n".join(
        evidence["logs"]["raw_logs"]
    )

    result = verify_observation(
        observation="Database connection timeout",
        source_text=log_text
    )

    print(result)
    assert result["status"] == "SUPPORTED"

    # Test 2: Supported metric observation
    print("\nTEST 2: SUPPORTED METRIC OBSERVATION")

    metric_text = str(
        evidence["metrics"]["metrics"]
    )

    result = verify_observation(
        observation="CPU utilization is 95.0",
        source_text=metric_text
    )

    print(result)
    assert result["status"] == "SUPPORTED"

    # Test 3: Unsupported numeric claim
    print("\nTEST 3: UNSUPPORTED OBSERVATION")

    result = verify_observation(
        observation="Database connection pool utilization is 20",
        source_text=metric_text
    )

    print(result)
    assert result["status"] == "UNSUPPORTED"
    assert result["missing_numbers"] == ["20"]

    # Test 4: Verify a complete investigation
    print("\nTEST 4: INVESTIGATION VERIFICATION")

    investigation = {
        "hypothesis": "Database connection pool exhaustion",

        "supporting_evidence": [
            {
                "source": "logs",
                "observation": "Database connection timeout",
                "evidence_quote": "Database connection timeout"
            },
            {
                "source": "metrics",
                "observation": "CPU utilization is 95.0",
                "evidence_quote": "cpu_utilization: 95.0"
            }
        ],

        "contradictory_evidence": []
    }

    result = verify_investigation(
        investigation,
        evidence
    )

    print("Verification passed:", result["passed"])

    print(
        "Verified supporting sources:",
        result["verified_supporting_sources"]
    )

    print("Supported:", result["supported"])
    print("Unsupported:", result["unsupported"])

    assert result["passed"] is True

    assert set(
        result["verified_supporting_sources"]
    ) == {"logs", "metrics"}

    print("\nALL EVIDENCE GROUNDING TESTS PASSED")


if __name__ == "__main__":
    test_evidence_grounding()
