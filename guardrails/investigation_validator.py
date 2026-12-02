
from guardrails.evidence_guardrail import (
    validate_evidence_bundle
)

from guardrails.confidence_guardrail import (
    assess_hypothesis
)


def validate_investigation(
    evidence: dict,
    hypothesis: str,
    supporting_sources: list,
    contradictory_evidence: list = None
) -> dict:
    """
    Run evidence completeness and confidence validation
    for an incident investigation.
    """

    # Stage 1: Validate evidence availability
    evidence_result = validate_evidence_bundle(evidence)

    # Stage 2: Assess hypothesis support
    confidence_result = assess_hypothesis(
        hypothesis=hypothesis,
        supporting_sources=supporting_sources,
        contradictory_evidence=contradictory_evidence
    )

    # Stage 3: Determine investigation status
    if not evidence_result["passed"]:

        investigation_status = "BLOCKED_MISSING_EVIDENCE"

    elif confidence_result["confidence_level"] == "Low":

        investigation_status = "NEEDS_MORE_EVIDENCE"

    else:

        investigation_status = "READY_FOR_HUMAN_REVIEW"

    return {
        "hypothesis": hypothesis,
        "investigation_status": investigation_status,
        "evidence_validation": evidence_result,
        "confidence_assessment": confidence_result,
        "human_review_required": True
    }
