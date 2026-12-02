
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt

# Evidence collection tools
from tools.incident_reader import read_incident
from tools.log_reader import read_logs
from tools.metrics_reader import read_metrics
from tools.runbook_reader import read_runbook
from tools.additional_evidence_reader import read_additional_evidence

# Historical retrieval
from retrievers.hybrid_retriever import hybrid_search

# Complete investigation pipeline
from agents.investigation_pipeline import run_investigation_pipeline


# ============================================================
# 1. SHARED WORKFLOW STATE
# ============================================================

class InvestigationState(TypedDict):
    incident_id: str

    # Evidence
    evidence: dict
    evidence_history: list

    # Evidence collection
    collection_errors: list

    # Investigation
    pipeline_result: dict
    investigation_status: str
    investigation_round: int
    max_investigation_rounds: int

    # Human review
    human_review_required: bool
    review_decision: str
    review_feedback: str


# ============================================================
# 2. INITIAL EVIDENCE COLLECTION
# ============================================================

def collect_evidence(state: InvestigationState):

    incident_id = state["incident_id"]

    evidence = {}
    collection_errors = []

    print("\n========== EVIDENCE COLLECTION ==========")

    # Incident
    try:
        evidence["incident"] = read_incident(incident_id)
        print("Incident collected.")

    except Exception as error:
        evidence["incident"] = {}
        collection_errors.append(f"Incident: {error}")

    # Logs
    try:
        evidence["logs"] = read_logs("payment_api.log")
        print("Logs collected.")

    except Exception as error:
        evidence["logs"] = {}
        collection_errors.append(f"Logs: {error}")

    # Metrics
    try:
        evidence["metrics"] = read_metrics(
            "payment_api_metrics.txt"
        )
        print("Metrics collected.")

    except Exception as error:
        evidence["metrics"] = {}
        collection_errors.append(f"Metrics: {error}")

    # Runbook
    try:
        evidence["runbook"] = read_runbook(
            "payment_database_runbook.txt"
        )
        print("Runbook collected.")

    except Exception as error:
        evidence["runbook"] = {}
        collection_errors.append(f"Runbook: {error}")

    # Historical incidents
    try:
        incident_text = evidence.get(
            "incident", {}
        ).get("raw_text", "")

        raw_logs = evidence.get(
            "logs", {}
        ).get("raw_logs", [])

        log_text = "\n".join(raw_logs)

        retrieval_query = f"{incident_text}\n{log_text}"

        if not retrieval_query.strip():
            raise ValueError(
                "No incident or log text available"
            )

        evidence["historical_incidents"] = hybrid_search(
            query=retrieval_query,
            top_k=3
        )

        print("Historical incidents retrieved.")

    except Exception as error:
        evidence["historical_incidents"] = []
        collection_errors.append(
            f"Historical retrieval: {error}"
        )

    print(
        "Evidence collection completed:",
        len(evidence),
        "sources"
    )

    # Record initial evidence collection.
    evidence_history = list(
        state.get("evidence_history", [])
    )

    evidence_history.append({
        "round": 1,
        "evidence_sources": list(evidence.keys())
    })

    return {
        "evidence": evidence,
        "collection_errors": collection_errors,
        "evidence_history": evidence_history,
        "investigation_round": 1
    }


# ============================================================
# 3. AI INVESTIGATION
# ============================================================

def investigate_incident(state: InvestigationState):

    print("\n========== AI INVESTIGATION ==========")

    print(
        "Investigation round:",
        state["investigation_round"]
    )

    result = run_investigation_pipeline(
        state["evidence"]
    )

    print("Investigation pipeline completed.")

    return {
        "pipeline_result": result,
        "investigation_status": result["investigation_status"],
        "human_review_required": result["human_review_required"]
    }


# ============================================================
# 4. ROUTE INVESTIGATION TO HUMAN REVIEW
# ============================================================

def route_investigation(state: InvestigationState):

    print("\n========== INVESTIGATION ROUTING ==========")

    print(
        "Investigation status:",
        state["investigation_status"]
    )

    print("Routing investigation to human review.")

    return "human_review"


# ============================================================
# 5. HUMAN REVIEW
# ============================================================

def human_review(state: InvestigationState):

    investigation = state["pipeline_result"]["investigation"]

    confidence = state["pipeline_result"]["confidence_assessment"]

    confidence_level = confidence["confidence_level"]

    print("\n========== HUMAN REVIEW ==========")

    print("Incident ID:", state["incident_id"])
    print("Hypothesis:", investigation["hypothesis"])
    print("Confidence:", confidence_level)
    print("Confidence score:", confidence["confidence_score"])

    # Low-confidence investigations cannot be approved.
    if confidence_level == "Low":

        allowed_decisions = [
            "reject",
            "request_more_evidence"
        ]

    else:

        allowed_decisions = [
            "approve",
            "reject",
            "request_more_evidence"
        ]

    # Pause workflow and wait for engineer input.
    decision = interrupt({
        "message": "Review the AI-generated investigation.",
        "incident_id": state["incident_id"],
        "investigation_round": state["investigation_round"],
        "hypothesis": investigation["hypothesis"],
        "confidence": confidence_level,
        "confidence_score": confidence["confidence_score"],
        "allowed_decisions": allowed_decisions
    })

    # Validate engineer decision.
    if decision not in allowed_decisions:

        raise ValueError(
            f"Decision '{decision}' is not allowed "
            f"for confidence level '{confidence_level}'. "
            f"Allowed decisions: {allowed_decisions}"
        )

    print("\nHuman decision received:", decision)

    return {
        "review_decision": decision
    }


# ============================================================
# 6. ROUTE HUMAN DECISION
# ============================================================

def route_human_decision(state: InvestigationState):

    decision = state["review_decision"]

    if decision == "approve":
        return "approved"

    elif decision == "reject":
        return "rejected"

    elif decision == "request_more_evidence":
        return "request_more_evidence"

    raise ValueError(
        f"Unknown review decision: {decision}"
    )


# ============================================================
# 7. APPROVAL NODE
# ============================================================

def approved(state: InvestigationState):

    print("\n========== INVESTIGATION APPROVED ==========")

    print("Human engineer approved the investigation.")

    return {
        "investigation_status": "HUMAN_APPROVED",
        "human_review_required": False
    }


# ============================================================
# 8. REJECTION NODE
# ============================================================

def rejected(state: InvestigationState):

    print("\n========== INVESTIGATION REJECTED ==========")

    print("Human engineer rejected the investigation.")

    return {
        "investigation_status": "HUMAN_REJECTED",
        "human_review_required": False
    }


# ============================================================
# 9. HUMAN REQUESTS ADDITIONAL EVIDENCE
# ============================================================

def request_more_evidence(state: InvestigationState):

    print("\n========== ADDITIONAL EVIDENCE REQUESTED ==========")

    print("Incident ID:", state["incident_id"])

    print("The engineer requested additional evidence.")

    print("The investigation requires further analysis.")

    return {
        "investigation_status": "MORE_EVIDENCE_REQUESTED",
        "human_review_required": True
    }


# ============================================================
# 10. COLLECT ADDITIONAL EVIDENCE
# ============================================================

def collect_additional_evidence(state: InvestigationState):

    print("\n========== COLLECTING ADDITIONAL EVIDENCE ==========")

    # Preserve previously collected evidence.
    evidence = dict(state["evidence"])

    collection_errors = list(
        state.get("collection_errors", [])
    )

    additional_evidence = {}

    # Database connection diagnostics
    try:

        additional_evidence["database_connections"] = (
            read_additional_evidence(
                "database_connections.txt"
            )
        )

        print("Database connection diagnostics collected.")

    except Exception as error:

        collection_errors.append(
            f"Additional database diagnostics: {error}"
        )

    # Slow query diagnostics
    try:

        additional_evidence["slow_queries"] = (
            read_additional_evidence(
                "slow_queries.txt"
            )
        )

        print("Slow query diagnostics collected.")

    except Exception as error:

        collection_errors.append(
            f"Additional slow query diagnostics: {error}"
        )

    # Add new evidence without overwriting original evidence.
    evidence["additional_diagnostics"] = additional_evidence

    current_round = state.get("investigation_round", 1)

    next_round = current_round + 1

    # Preserve evidence collection history.
    evidence_history = list(
        state.get("evidence_history", [])
    )

    evidence_history.append({
        "round": next_round,
        "evidence_sources": list(additional_evidence.keys())
    })

    print("Additional evidence collection completed.")

    print("Next investigation round:", next_round)

    return {
        "evidence": evidence,
        "collection_errors": collection_errors,
        "evidence_history": evidence_history,
        "investigation_round": next_round,
        "review_feedback": ""
    }


# ============================================================
# 11. CHECK INVESTIGATION ROUND LIMIT
# ============================================================

def route_after_evidence_request(state: InvestigationState):

    current_round = state.get("investigation_round", 1)

    max_rounds = state.get(
        "max_investigation_rounds", 3
    )

    print("\n========== INVESTIGATION ROUND CHECK ==========")

    print("Current round:", current_round)

    print("Maximum rounds:", max_rounds)

    if current_round < max_rounds:

        print("Additional investigation is permitted.")

        return "collect_additional_evidence"

    print("Maximum investigation rounds reached.")

    return "max_rounds_reached"


# ============================================================
# 12. MAXIMUM ROUNDS REACHED
# ============================================================

def max_rounds_reached(state: InvestigationState):

    print("\n========== MAXIMUM INVESTIGATION ROUNDS REACHED ==========")

    print(
        "Maximum rounds:",
        state["max_investigation_rounds"]
    )

    return {
        "investigation_status": "MAX_ROUNDS_REACHED",
        "human_review_required": False
    }


# ============================================================
# 13. BUILD GRAPH
# ============================================================

graph_builder = StateGraph(InvestigationState)

# Register nodes
graph_builder.add_node(
    "collect_evidence",
    collect_evidence
)

graph_builder.add_node(
    "investigate_incident",
    investigate_incident
)

graph_builder.add_node(
    "human_review",
    human_review
)

graph_builder.add_node(
    "approved",
    approved
)

graph_builder.add_node(
    "rejected",
    rejected
)

graph_builder.add_node(
    "request_more_evidence",
    request_more_evidence
)

graph_builder.add_node(
    "collect_additional_evidence",
    collect_additional_evidence
)

graph_builder.add_node(
    "max_rounds_reached",
    max_rounds_reached
)


# ============================================================
# 14. DEFINE WORKFLOW EDGES
# ============================================================

# Initial workflow
graph_builder.add_edge(
    START,
    "collect_evidence"
)

graph_builder.add_edge(
    "collect_evidence",
    "investigate_incident"
)


# Every investigation goes to human review.
graph_builder.add_conditional_edges(
    "investigate_incident",
    route_investigation,
    {
        "human_review": "human_review"
    }
)


# Human decision routing
graph_builder.add_conditional_edges(
    "human_review",
    route_human_decision,
    {
        "approved": "approved",
        "rejected": "rejected",
        "request_more_evidence": "request_more_evidence"
    }
)


# Request more evidence -> retry limit check
graph_builder.add_conditional_edges(
    "request_more_evidence",
    route_after_evidence_request,
    {
        "collect_additional_evidence": "collect_additional_evidence",
        "max_rounds_reached": "max_rounds_reached"
    }
)


# Additional evidence -> rerun investigation
graph_builder.add_edge(
    "collect_additional_evidence",
    "investigate_incident"
)


# Terminal edges
graph_builder.add_edge("approved", END)
graph_builder.add_edge("rejected", END)
graph_builder.add_edge("max_rounds_reached", END)


# ============================================================
# 15. COMPILE GRAPH WITH CHECKPOINTING
# ============================================================

checkpointer = InMemorySaver()

investigation_graph = graph_builder.compile(
    checkpointer=checkpointer
)
