
def validate_evidence_bundle(evidence: dict) -> dict:
    """
    Validate whether sufficient investigation evidence
    has been collected.

    This checks evidence availability, not root-cause truth.
    """

    required_sources = [
        "incident",
        "logs",
        "metrics",
        "runbook",
        "historical_incidents"
    ]

    missing_sources = []
    warnings = []

    # Check required evidence sources
    for source in required_sources:

        if source not in evidence or not evidence[source]:
            missing_sources.append(source)

    # Validate active incident
    incident = evidence.get("incident", {})

    if incident and not incident.get("raw_text"):
        warnings.append("Active incident details are empty")

    # Validate logs
    logs = evidence.get("logs", {})

    if logs and logs.get("total_logs", 0) == 0:
        warnings.append("No application logs were collected")

    if logs and logs.get("error_logs") == []:
        warnings.append("No error logs were found")

    # Validate metrics
    metrics = evidence.get("metrics", {})

    if metrics and not metrics.get("metrics"):
        warnings.append("No system metrics were collected")

    # Validate runbook
    runbook = evidence.get("runbook", {})

    if runbook and not runbook.get("raw_text"):
        warnings.append("Runbook content is empty")

    # Validate historical incidents
    historical = evidence.get("historical_incidents", [])

    if not historical:
        warnings.append("No similar historical incidents found")

    passed = len(missing_sources) == 0

    return {
        "passed": passed,
        "missing_sources": missing_sources,
        "warnings": warnings,
        "evidence_sources_available": (
            len(required_sources) - len(missing_sources)
        ),
        "total_required_sources": len(required_sources)
    }
