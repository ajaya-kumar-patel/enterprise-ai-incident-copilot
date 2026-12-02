
import json
import requests


OLLAMA_URL = "http://localhost:11434/api/chat"

MODEL_NAME = "qwen3:1.7b"


# ============================================================
# 1. PREPARE EVIDENCE SUMMARY
# ============================================================

def prepare_evidence_summary(evidence: dict) -> dict:
    """
    Extract relevant evidence for the investigation LLM.

    Supports both original evidence and additional
    diagnostic evidence collected during iterative investigation.
    """

    incident = evidence.get("incident", {})
    logs = evidence.get("logs", {})
    metrics = evidence.get("metrics", {})
    runbook = evidence.get("runbook", {})
    historical = evidence.get("historical_incidents", [])

    additional = evidence.get(
        "additional_diagnostics", {}
    )

    database_connections = additional.get(
        "database_connections", {}
    )

    slow_queries = additional.get(
        "slow_queries", {}
    )

    return {
        "incident": incident.get("raw_text", ""),

        "logs": {
            "raw_entries": logs.get("raw_logs", []),
            "errors": logs.get("error_logs", []),
            "warnings": logs.get("warning_logs", [])
        },

        "metrics": {
            "raw_entries": [
                f"{name}: {value}"
                for name, value in metrics.get(
                    "metrics", {}
                ).items()
            ],
            "values": metrics.get("metrics", {}),
            "abnormal_metrics": metrics.get(
                "abnormal_metrics", {}
            )
        },

        "runbook": runbook.get("raw_text", ""),

        "historical_incidents": [
            {
                "filename": item.get("filename"),
                "rrf_score": item.get("rrf_score"),
                "raw_text": item.get("raw_text")
            }
            for item in historical
        ],

        # Additional evidence collected during investigation.
        "additional_diagnostics": {
            "database_connections": (
                database_connections.get("raw_text", "")
            ),
            "slow_queries": (
                slow_queries.get("raw_text", "")
            )
        }
    }


# ============================================================
# 2. CONTRADICTION VALIDATION
# ============================================================

def validate_contradictory_evidence(
    investigation: dict
) -> dict:
    """
    Remove observations that are not genuine contradictions.

    For this initial implementation, we conservatively
    clear model-generated contradictions. Contradiction
    assessment will be implemented separately.
    """

    investigation["contradictory_evidence"] = []

    return investigation


# ============================================================
# 3. GENERATE INVESTIGATION
# ============================================================

def generate_investigation(evidence: dict) -> dict:
    """
    Generate a root-cause investigation using Ollama.
    """

    evidence_summary = prepare_evidence_summary(evidence)

    system_prompt = """
    You are an enterprise Site Reliability Engineering
    incident investigation assistant.

    Investigate the incident using ONLY the supplied evidence.

    ========================================================
    EVIDENCE SOURCE RULES
    ========================================================

    You may use ONLY these six source names:

    1. incident
    2. logs
    3. metrics
    4. runbook
    5. historical_incidents
    6. additional_diagnostics

    IMPORTANT:

    The input JSON contains six top-level evidence sources.

    Use the top-level source name when citing evidence.

    Examples:

    - An observation from logs.errors must use source "logs".
    - An observation from logs.warnings must use source "logs".
    - An observation from metrics.values must use source "metrics".
    - An observation from metrics.abnormal_metrics must use source "metrics".
    - An observation from additional_diagnostics.database_connections
      must use source "additional_diagnostics".
    - An observation from additional_diagnostics.slow_queries
      must use source "additional_diagnostics".

    Never use nested field names as evidence sources.

    ========================================================
    EVIDENCE GROUNDING RULES
    ========================================================

    1. Every supporting_evidence item must contain:
       - source
       - evidence_quote
       - observation

    2. Every contradictory_evidence item must contain:
       - source
       - evidence_quote
       - observation

    3. evidence_quote must be copied verbatim from the
       corresponding source in the supplied evidence.

    4. Do not invent, modify, or paraphrase evidence_quote.

    5. observation may explain the meaning of the quote,
       but must not claim more than the quote supports.

    6. Use only the six source names listed above.

    7. If you cannot find a genuine supporting or contradictory
       quote, do not create an observation.

    8. Do not classify an observation as contradictory merely
       because it describes a symptom or a different incident.

    9. A quote from either additional diagnostic file must
       use source "additional_diagnostics".

    10. Preserve exact numbers, units and wording in evidence quotes.

    ========================================================
    INVESTIGATION RULES
    ========================================================

    1. Never invent observations, logs or metrics.

    2. Distinguish observations from hypotheses.

    3. A similar historical incident is supporting evidence,
       not contradictory evidence.

    4. Contradictory evidence must explicitly conflict
       with the proposed hypothesis.

    5. Do not treat an unverified alternative as an established fact.

    6. If an alternative hypothesis lacks supporting evidence,
       clearly state that it is unverified.

    7. Do not claim a root cause is confirmed unless evidence
       establishes it.

    8. Do not recommend destructive production actions.

    9. Cite the source of every supporting or contradictory
       observation.

    10. Use the exact six source names listed above.

    11. High error rates, high CPU utilization, high latency,
        and failed transactions are not automatically contradictory
        evidence. They may support the existence or severity
        of an incident.

    12. Only classify an observation as contradictory if it
        provides a reason to doubt or rule out the proposed
        hypothesis.

    13. If no genuinely contradictory evidence exists,
        return an empty contradictory_evidence list.

    14. Describe the hypothesis as a probable explanation,
        not a confirmed root cause, unless confirmation
        is supported by evidence.

    15. Do not assume that slow queries caused connection pool
        exhaustion. Explain the possible relationship as a
        hypothesis unless the evidence establishes causality.

    16. Additional diagnostics collected during a later
        investigation round must be considered alongside
        the original evidence.

    17. Do not increase confidence merely because more evidence
        was collected. Its relevance and verification matter.

    ========================================================
    SOURCE ATTRIBUTION RULES
    ========================================================

    - Use source "logs" only for actual application log entries.
    - Use source "metrics" only for structured metric values.
    - Use source "additional_diagnostics" for database connection
      diagnostics and slow query reports.
    - A timestamped WARNING or ERROR entry belongs to logs,
      even if it mentions a metric.
    - Never classify a log entry as metrics.
    - For metric observations, quote the exact metric entry
      from the metrics section.
    - For additional diagnostics, quote the exact text from
      the corresponding diagnostic report.

    ========================================================
    REQUIRED JSON STRUCTURE
    ========================================================

    Return valid JSON only.

    {
        "hypothesis": "Root cause hypothesis",
        "supporting_evidence": [
            {
                "source": "logs",
                "evidence_quote": "Exact text copied from the logs",
                "observation": "Explanation of what the log entry indicates"
            }
        ],
        "contradictory_evidence": [],
        "alternative_hypotheses": [],
        "recommended_checks": [],
        "uncertainty": "Remaining uncertainty"
    }
    """

    user_prompt = f"""
    Investigate this incident using the evidence below.

    Pay particular attention to any additional diagnostics
    collected during previous investigation rounds.

    Compare the original evidence with the additional diagnostics.

    Do not assume that a correlation proves causation.

    EVIDENCE:

    {json.dumps(evidence_summary, indent=2)}

    Return your investigation in the required JSON format.
    """

    payload = {
        "model": MODEL_NAME,

        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],

        "stream": False,

        "format": "json",

        "think": False,

        "options": {
            "temperature": 0.1
        }
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=180
    )

    response.raise_for_status()

    response_data = response.json()

    content = response_data["message"]["content"]

    try:
        investigation = json.loads(content)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"LLM returned invalid JSON: {content}"
        ) from error

    # ========================================================
    # 4. VALIDATE REQUIRED FIELDS
    # ========================================================

    required_fields = [
        "hypothesis",
        "supporting_evidence",
        "contradictory_evidence",
        "alternative_hypotheses",
        "recommended_checks",
        "uncertainty"
    ]

    for field in required_fields:

        if field not in investigation:
            raise ValueError(
                f"Missing required field: {field}"
            )

    if not isinstance(investigation["hypothesis"], str):
        raise ValueError("Hypothesis must be a string")

    if not investigation["hypothesis"].strip():
        raise ValueError("Hypothesis cannot be empty")

    for field in [
        "supporting_evidence",
        "contradictory_evidence",
        "alternative_hypotheses",
        "recommended_checks"
    ]:

        if not isinstance(investigation[field], list):
            raise ValueError(
                f"{field} must be a list"
            )

    # ========================================================
    # 5. VALIDATE EVIDENCE SOURCE NAMES
    # ========================================================

    allowed_sources = {
        "incident",
        "logs",
        "metrics",
        "runbook",
        "historical_incidents",
        "additional_diagnostics"
    }

    for field in [
        "supporting_evidence",
        "contradictory_evidence"
    ]:

        for item in investigation[field]:

            if not isinstance(item, dict):
                raise ValueError(
                    f"Invalid evidence item in {field}"
                )

            source = item.get("source")

            if source not in allowed_sources:
                raise ValueError(
                    f"Invalid evidence source: {source}. "
                    f"Allowed sources: {sorted(allowed_sources)}"
                )

            observation = item.get("observation")

            if (
                not isinstance(observation, str)
                or not observation.strip()
            ):
                raise ValueError(
                    f"Invalid observation in {field}"
                )

            evidence_quote = item.get("evidence_quote")

            if not isinstance(evidence_quote, str):
                raise ValueError(
                    "Evidence quote must be a string."
                )

            if len(evidence_quote.strip()) < 12:
                raise ValueError(
                    "Evidence quote is too short."
                )

    # ========================================================
    # 6. CONSERVATIVE CONTRADICTION HANDLING
    # ========================================================

    investigation = validate_contradictory_evidence(
        investigation
    )

    return investigation
