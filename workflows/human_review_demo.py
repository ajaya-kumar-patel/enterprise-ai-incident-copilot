
from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt


class ReviewState(TypedDict):
    incident_id: str
    hypothesis: str
    review_decision: str


def investigate(state: ReviewState):

    print("\nAI INVESTIGATION EXECUTED")

    return {
        "hypothesis": (
            "Database connection pool exhaustion "
            "may be causing payment failures."
        )
    }


def human_review(state: ReviewState):

    print("\nWAITING FOR HUMAN REVIEW")

    # Pause execution and request an engineer's decision.
    decision = interrupt({
        "message": "Please review the AI investigation.",
        "incident_id": state["incident_id"],
        "hypothesis": state["hypothesis"],
        "allowed_decisions": [
            "approve",
            "reject"
        ]
    })

    print("\nHUMAN DECISION RECEIVED:", decision)

    return {
        "review_decision": decision
    }


# Build the graph.
builder = StateGraph(ReviewState)

builder.add_node("investigate", investigate)
builder.add_node("human_review", human_review)

builder.add_edge(START, "investigate")
builder.add_edge("investigate", "human_review")
builder.add_edge("human_review", END)


# Add an in-memory checkpointer.
checkpointer = InMemorySaver()

# Compile the graph with checkpointing.
human_review_graph = builder.compile(
    checkpointer=checkpointer
)
