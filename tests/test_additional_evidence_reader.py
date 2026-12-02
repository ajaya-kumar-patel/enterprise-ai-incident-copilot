
from tools.additional_evidence_reader import (
    read_additional_evidence
)


def test_additional_evidence_reader():

    connections = read_additional_evidence(
        "database_connections.txt"
    )

    queries = read_additional_evidence(
        "slow_queries.txt"
    )

    print("\nDATABASE CONNECTION EVIDENCE")
    print(connections["raw_text"])

    print("\nSLOW QUERY EVIDENCE")
    print(queries["raw_text"])

    assert connections["status"] == "collected"
    assert queries["status"] == "collected"

    assert "Active Database Connections: 98" in connections["raw_text"]
    assert "Average Execution Time: 4.2 seconds" in queries["raw_text"]

    print("\nADDITIONAL EVIDENCE READER TEST PASSED")


if __name__ == "__main__":
    test_additional_evidence_reader()
