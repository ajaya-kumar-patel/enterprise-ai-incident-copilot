
from langgraph.types import Command

from workflows.human_review_demo import human_review_graph


def test_human_review_demo():

    # Every workflow execution needs a stable thread ID.
    config = {
        "configurable": {
            "thread_id": "INC-1001-review"
        }
    }

    initial_state = {
        "incident_id": "INC-1001",
        "hypothesis": "",
        "review_decision": ""
    }

    print("\n========== STARTING INVESTIGATION ==========")

    # First invocation: graph should pause at interrupt().
    result = human_review_graph.invoke(
        initial_state,
        config=config
    )

    print("\n========== WORKFLOW PAUSED ==========")

    print("Interrupt information:", result)

    # Inspect the saved graph state.
    snapshot = human_review_graph.get_state(config)

    print("\nNEXT NODES:", snapshot.next)

    print("SAVED STATE:", snapshot.values)

    # Resume with an engineer's decision.
    print("\n========== RESUMING WORKFLOW ==========")

    result = human_review_graph.invoke(
        Command(resume="approve"),
        config=config
    )

    print("\n========== FINAL RESULT ==========")

    print(result)

    assert result["review_decision"] == "approve"

    print("\nHUMAN REVIEW TEST PASSED")


if __name__ == "__main__":
    test_human_review_demo()
