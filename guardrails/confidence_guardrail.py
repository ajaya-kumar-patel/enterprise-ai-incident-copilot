
# Evidence source weights.
# These are initial engineering heuristics, not learned probabilities.

EVIDENCE_WEIGHTS = {
    "logs": 0.30,
    "metrics": 0.25,
    "historical_incidents": 0.20,
    "runbook": 0.10,
    "incident": 0.15
}

CONTRADICTION_PENALTY = 0.20


def assess_hypothesis(
    hypothesis: str,
    supporting_sources: list,
    contradictory_evidence: list = None
) -> dict:
    """
    Assess the evidence supporting a root-cause hypothesis.

    This is a deterministic heuristic score, not a
    statistically calibrated probability.
    """

    if not hypothesis or not hypothesis.strip():
        raise ValueError("Hypothesis cannot be empty")

    if not isinstance(supporting_sources, list):
        raise ValueError("supporting_sources must be a list")

    if contradictory_evidence is None:
        contradictory_evidence = []

    if not isinstance(contradictory_evidence, list):
        raise ValueError("contradictory_evidence must be a list")

    # Remove duplicate sources
    supporting_sources = list(set(supporting_sources))

    # Validate source names
    invalid_sources = [
        source for source in supporting_sources
        if source not in EVIDENCE_WEIGHTS
    ]

    if invalid_sources:
        raise ValueError(
            f"Invalid evidence sources: {invalid_sources}"
        )

    # Calculate positive evidence score
    base_score = sum(
        EVIDENCE_WEIGHTS[source]
        for source in supporting_sources
    )

    # Apply penalty for contradictory evidence
    penalty = (
        len(contradictory_evidence) * CONTRADICTION_PENALTY
    )

    final_score = max(0.0, base_score - penalty)
    final_score = min(1.0, final_score)

    # Determine confidence level
    if final_score >= 0.70:
        confidence_level = "High"
        recommendation = (
            "Prioritize this hypothesis for investigation. "
            "Validate it before confirming the root cause."
        )

    elif final_score >= 0.40:
        confidence_level = "Medium"
        recommendation = (
            "Collect additional evidence before accepting "
            "this hypothesis."
        )

    else:
        confidence_level = "Low"
        recommendation = (
            "Insufficient supporting evidence. "
            "Investigate alternative explanations."
        )

    return {
        "hypothesis": hypothesis,
        "base_score": round(base_score, 4),
        "contradiction_penalty": round(penalty, 4),
        "confidence_score": round(final_score, 4),
        "confidence_level": confidence_level,
        "supporting_sources": supporting_sources,
        "contradictory_evidence": contradictory_evidence,
        "recommendation": recommendation,
        "human_review_required": True
    }
