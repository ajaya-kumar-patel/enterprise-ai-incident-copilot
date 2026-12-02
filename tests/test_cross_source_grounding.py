
from tools.metrics_reader import read_metrics
from tools.runbook_reader import read_runbook

from guardrails.evidence_grounding import (
    verify_metric_against_runbook
)


def test_cross_source_grounding():

    evidence = {
        "metrics": read_metrics(
            "payment_api_metrics.txt"
        ),
        "runbook": read_runbook(
            "payment_database_runbook.txt"
        )
    }

    print("\nTEST 1: ACTUAL EVIDENCE")

    result = verify_metric_against_runbook(evidence)

    print(result)

    assert result["check_performed"] is True
    assert result["observed_value"] == 98.0
    assert result["threshold"] == 80.0
    assert result["exceeded_threshold"] is True

    print("\nTEST 2: THRESHOLD NOT EXCEEDED")

    test_evidence = {
        **evidence,
        "metrics": {
            "metrics": {
                "database_connection_pool": 70.0
            }
        }
    }

    result = verify_metric_against_runbook(test_evidence)

    print(result)

    assert result["check_performed"] is True
    assert result["exceeded_threshold"] is False
    assert result["verified"] is False

    print("\nTEST 3: MISSING RUNBOOK THRESHOLD")

    test_evidence = {
        **evidence,
        "runbook": {
            "raw_text": "Check database connectivity."
        }
    }

    result = verify_metric_against_runbook(test_evidence)

    print(result)

    assert result["check_performed"] is False

    print("\nALL CROSS-SOURCE TESTS PASSED")


if __name__ == "__main__":
    test_cross_source_grounding()
