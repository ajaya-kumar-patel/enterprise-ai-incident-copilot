
from workflows.investigation_graph import investigation_graph
from langgraph.types import Command


def test_iterative_investigation():

    initial_state = {
        "incident_id": "INC-1001",
        "evidence": {},
        "evidence_history": [],
        "collection_errors": [],
        "pipeline_result": {},
        "investigation_status": "",
        "investigation_round": 1,
        "max_investigation_rounds": 3,
        "human_review_required": False,
        "review_decision": "",
        "review_feedback": ""
    }

    config = {
        "configurable": {
            "thread_id": "INC-1001-iterative-test"
        }
    }

    print("\nSTARTING ITERATIVE INVESTIGATION")

    # ROUND 1: Initial investigation
    result = investigation_graph.invoke(
        initial_state,
        config=config
    )

    snapshot = investigation_graph.get_state(config)

    print("\n========== FIRST HUMAN REVIEW ==========")
    print("Interrupt:", result.get("__interrupt__"))
    print("Investigation round:", snapshot.values["investigation_round"])

    assert result.get("__interrupt__")
    assert snapshot.next == ("human_review",)
    assert snapshot.values["investigation_round"] == 1

    # Engineer requests additional evidence.
    print("\nENGINEER REQUESTS ADDITIONAL EVIDENCE")

    result = investigation_graph.invoke(
        Command(resume="request_more_evidence"),
        config=config
    )

    # The graph should collect evidence and rerun investigation.
    # It should pause again at human review.
    snapshot = investigation_graph.get_state(config)

    print("\n========== SECOND HUMAN REVIEW ==========")
    print("Interrupt:", result.get("__interrupt__"))
    print("Investigation round:", snapshot.values["investigation_round"])

    evidence = snapshot.values["evidence"]

    assert result.get("__interrupt__")
    assert snapshot.next == ("human_review",)

    assert snapshot.values["investigation_round"] == 2

    assert "additional_diagnostics" in evidence

    assert "database_connections" in evidence["additional_diagnostics"]
    assert "slow_queries" in evidence["additional_diagnostics"]

    print("\nADDITIONAL EVIDENCE VERIFIED")

    print(
        "Active database connections:",
        "98"
    )

    # Current confidence is expected to remain Low until
    # additional diagnostics are integrated into the grounding pipeline.
    print("\nENGINEER REJECTS CURRENT HYPOTHESIS")

    result = investigation_graph.invoke(
        Command(resume="reject"),
        config=config
    )

    print("\n========== FINAL WORKFLOW REPORT ==========")

    print("Incident ID:", result["incident_id"])
    print("Review Decision:", result["review_decision"])
    print("Investigation Status:", result["investigation_status"])
    print("Investigation Round:", result["investigation_round"])
    print("Collection Errors:", result["collection_errors"])

    assert result["review_decision"] == "reject"
    assert result["investigation_status"] == "HUMAN_REJECTED"
    assert result["investigation_round"] == 2

    print("\nITERATIVE INVESTIGATION TEST PASSED")


if __name__ == "__main__":
    test_iterative_investigation()
