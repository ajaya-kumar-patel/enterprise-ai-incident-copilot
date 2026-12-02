from guardrails.evidence_grounding import (
    verify_metric_against_runbook
)

from agents.investigation_agent import generate_investigation

from guardrails.evidence_guardrail import (
    validate_evidence_bundle
)

from guardrails.confidence_guardrail import (
    assess_hypothesis
)

from guardrails.evidence_grounding import (
    verify_investigation
)


def run_investigation_pipeline(evidence: dict) -> dict:

    # STEP 1: Validate evidence availability
    evidence_validation = validate_evidence_bundle(evidence)

    if not evidence_validation["passed"]:

        return {
            "investigation": None,
            "evidence_validation": evidence_validation,
            "grounding_verification": None,
            "confidence_assessment": None,
            "investigation_status": "BLOCKED_MISSING_EVIDENCE",
            "human_review_required": True
        }

    # STEP 2: Generate LLM investigation
    investigation = generate_investigation(evidence)

    # STEP 3: Verify every LLM-generated observation
    grounding_result = verify_investigation(
        investigation=investigation,
        evidence=evidence
    )

    # STEP 3B: Cross-source verification
    cross_source_result = verify_metric_against_runbook(
        evidence=evidence
    )

    cross_source_findings = []
    if cross_source_result["verified"]:
        cross_source_findings.append({
            "finding": (
                "Database connection pool utilization "
                "exceeded the documented runbook threshold."
            ),
            "observed_value": cross_source_result["observed_value"],
            "threshold": cross_source_result["threshold"],
            "evidence_sources": ["metrics", "runbook"],
            "verified": True
        })

    # STEP 4: Use only fully supported evidence sources
    verified_supporting_sources = list(
        grounding_result["verified_supporting_sources"]
    )

    # Add metrics and runbook only when the
    # cross-source threshold comparison is verified.
    # if cross_source_result["verified"]:

    #     for source in ["metrics", "runbook"]:

    #         if source not in verified_supporting_sources:
    #             verified_supporting_sources.append(source)

    # Only verified contradictions should affect confidence.
    verified_contradictions = [
        item["observation"]
        for item in grounding_result["results"][
            "contradictory_evidence"
        ]
        if item["verification"]["status"] == "SUPPORTED"
    ]

    # STEP 5: Assess confidence using verified sources
    confidence_result = assess_hypothesis(
        hypothesis=investigation["hypothesis"],
        supporting_sources=verified_supporting_sources,
        contradictory_evidence=verified_contradictions
    )

    # STEP 6: Determine investigation status
    if confidence_result["confidence_level"] == "Low":

        investigation_status = "NEEDS_MORE_EVIDENCE"

    else:

        investigation_status = "READY_FOR_HUMAN_REVIEW"

    return {
        "investigation": investigation,
        "evidence_validation": evidence_validation,
        "grounding_verification": grounding_result,
        "cross_source_verification": cross_source_result,
        "cross_source_findings": cross_source_findings,
        "confidence_assessment": confidence_result,
        "investigation_status": investigation_status,
        "human_review_required": True
    }
