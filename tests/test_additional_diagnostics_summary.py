
from agents.investigation_agent import prepare_evidence_summary
from tools.additional_evidence_reader import read_additional_evidence


def test_additional_diagnostics_summary():

    evidence = {
        "additional_diagnostics": {
            "database_connections": read_additional_evidence(
                "database_connections.txt"
            ),
            "slow_queries": read_additional_evidence(
                "slow_queries.txt"
            )
        }
    }

    summary = prepare_evidence_summary(evidence)

    diagnostics = summary["additional_diagnostics"]

    print("\nDATABASE CONNECTION DIAGNOSTICS")
    print(diagnostics["database_connections"])

    print("\nSLOW QUERY DIAGNOSTICS")
    print(diagnostics["slow_queries"])

    assert "Active Database Connections: 98" in (
        diagnostics["database_connections"]
    )

    assert "Waiting Requests: 24" in (
        diagnostics["database_connections"]
    )

    assert "Average Execution Time: 4.2 seconds" in (
        diagnostics["slow_queries"]
    )

    print("\nADDITIONAL DIAGNOSTICS SUMMARY TEST PASSED")


if __name__ == "__main__":
    test_additional_diagnostics_summary()
