
from guardrails.confidence_guardrail import assess_hypothesis


hypothesis = "Database connection pool exhaustion"


# Test 1: Strong supporting evidence
high_result = assess_hypothesis(
    hypothesis=hypothesis,
    supporting_sources=[
        "logs",
        "metrics",
        "historical_incidents",
        "runbook"
    ]
)

print("TEST 1: HIGH CONFIDENCE")
print("=" * 50)
print("Hypothesis:", high_result["hypothesis"])
print("Confidence Score:", high_result["confidence_score"])
print("Confidence Level:", high_result["confidence_level"])
print("Recommendation:", high_result["recommendation"])
print("Human Review Required:", high_result["human_review_required"])


# Test 2: Moderate supporting evidence
medium_result = assess_hypothesis(
    hypothesis=hypothesis,
    supporting_sources=[
        "logs",
        "historical_incidents"
    ]
)

print("\nTEST 2: MEDIUM CONFIDENCE")
print("=" * 50)
print("Confidence Score:", medium_result["confidence_score"])
print("Confidence Level:", medium_result["confidence_level"])


# Test 3: Weak supporting evidence
low_result = assess_hypothesis(
    hypothesis=hypothesis,
    supporting_sources=[
        "runbook"
    ]
)

print("\nTEST 3: LOW CONFIDENCE")
print("=" * 50)
print("Confidence Score:", low_result["confidence_score"])
print("Confidence Level:", low_result["confidence_level"])


# Test 4: Contradictory evidence
contradiction_result = assess_hypothesis(
    hypothesis=hypothesis,
    supporting_sources=[
        "logs",
        "metrics",
        "historical_incidents"
    ],
    contradictory_evidence=[
        "Database connection pool utilization is normal"
    ]
)

print("\nTEST 4: CONTRADICTORY EVIDENCE")
print("=" * 50)
print("Base Score:", contradiction_result["base_score"])
print("Penalty:", contradiction_result["contradiction_penalty"])
print("Final Score:", contradiction_result["confidence_score"])
print("Confidence Level:", contradiction_result["confidence_level"])
print("Human Review Required:", contradiction_result["human_review_required"])
