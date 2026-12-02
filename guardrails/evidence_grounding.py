
import re
from decimal import Decimal, InvalidOperation


ALLOWED_SOURCES = {
    "incident",
    "logs",
    "metrics",
    "runbook",
    "historical_incidents",
    "additional_diagnostics",
}


STOP_WORDS = {
    "the", "a", "an", "is", "are", "was", "were",
    "and", "or", "of", "to", "in", "on", "at",
    "for", "with", "from", "by", "as", "that",
    "this", "it", "its", "be", "been", "being",
    "observed", "indicating", "indicates",
    "evidence", "source", "during", "incident",
    "above", "below", "exceeds", "exceeding",
    "shows", "showing", "reported",
}


def tokenize(text: str) -> set:
    """
    Extract meaningful alphabetic tokens.

    Numeric claims are checked separately using extract_numbers().
    """

    text = text.lower().replace("_", " ")

    tokens = re.findall(r"[a-z]+", text)

    return {
        token
        for token in tokens
        if token not in STOP_WORDS
    }


def extract_numbers(text: str) -> set:
    """
    Extract and normalize numeric values.

    Examples:
        95.0 -> 95
        95   -> 95
        0.50 -> 0.5
    """

    raw_numbers = re.findall(
        r"\d+(?:\.\d+)?",
        text
    )

    normalized_numbers = set()

    for number in raw_numbers:
        try:
            normalized = Decimal(number).normalize()
            normalized_numbers.add(format(normalized, "f"))
        except InvalidOperation:
            continue

    return normalized_numbers


def normalize_whitespace(text: str) -> str:
    """Normalize whitespace and case for quote comparison."""

    return re.sub(
        r"\s+",
        " ",
        text
    ).strip().lower()


def verify_evidence_quote(
    evidence_quote: str,
    source_text: str
) -> dict:
    """
    Verify whether an exact evidence quote exists
    in the original source.

    Whitespace and letter case differences are ignored.
    Punctuation and wording must otherwise match.
    """

    if not isinstance(evidence_quote, str):
        return {
            "verified": False,
            "reason": "Evidence quote must be a string."
        }

    normalized_quote = normalize_whitespace(evidence_quote)
    normalized_source = normalize_whitespace(source_text)

    if len(normalized_quote) < 12:
        return {
            "verified": False,
            "reason": "Evidence quote is too short."
        }

    if normalized_quote in normalized_source:
        return {
            "verified": True,
            "reason": "Exact quote found in source."
        }

    return {
        "verified": False,
        "reason": "Evidence quote not found in source."
    }


def get_source_text(evidence: dict, source: str) -> str:
    """Convert an evidence source into searchable text."""

    if source == "incident":
        return evidence.get(
            "incident", {}
        ).get("raw_text", "")

    if source == "logs":
        logs = evidence.get("logs", {})
        raw_logs = logs.get("raw_logs", [])

        if isinstance(raw_logs, list):
            raw_logs = "\n".join(str(item) for item in raw_logs)

        return "\n".join([
            str(raw_logs),
            str(logs.get("error_logs", [])),
            str(logs.get("warning_logs", [])),
        ])

    if source == "metrics":
        metrics = evidence.get("metrics", {})
        values = metrics.get("metrics", {})

        return "\n".join(
            f"{name}: {value}"
            for name, value in values.items()
        )

    if source == "runbook":
        return evidence.get(
            "runbook", {}
        ).get("raw_text", "")

    if source == "historical_incidents":
        historical = evidence.get(
            "historical_incidents", []
        )

        return "\n".join(
            str(item.get("filename", ""))
            + "\n"
            + str(item.get("raw_text", ""))
            for item in historical
        )

    if source == "additional_diagnostics":
        additional = evidence.get(
            "additional_diagnostics", {}
        )

        database_connections = additional.get(
            "database_connections", {}
        )

        slow_queries = additional.get(
            "slow_queries", {}
        )

        database_text = database_connections.get(
            "raw_text", ""
        )

        slow_query_text = slow_queries.get(
            "raw_text", ""
        )

        return "\n".join([
            "DATABASE CONNECTION DIAGNOSTICS",
            str(database_text),
            "SLOW QUERY DIAGNOSTICS",
            str(slow_query_text),
        ])

    raise ValueError(
        f"Unsupported evidence source: {source}"
    )


def verify_observation(
    observation: str,
    source_text: str
) -> dict:
    """
    Check whether an observation is textually grounded
    in the supplied source.
    """

    observation_tokens = tokenize(observation)
    source_tokens = tokenize(source_text)

    if not observation_tokens:
        return {
            "status": "UNSUPPORTED",
            "coverage": 0.0,
            "matched_terms": [],
            "missing_terms": [],
            "missing_numbers": [],
        }

    matched_terms = observation_tokens & source_tokens
    missing_terms = observation_tokens - source_tokens

    coverage = (
        len(matched_terms) / len(observation_tokens)
    )

    # Numeric claims must be present in the source.
    observation_numbers = extract_numbers(observation)
    source_numbers = extract_numbers(source_text)

    missing_numbers = (
        observation_numbers - source_numbers
    )

    # Determine verification status.
    if coverage >= 0.65 and not missing_numbers:
        status = "SUPPORTED"
    elif coverage >= 0.35 and not missing_numbers:
        status = "PARTIALLY_SUPPORTED"
    else:
        status = "UNSUPPORTED"

    return {
        "status": status,
        "coverage": round(coverage, 3),
        "matched_terms": sorted(matched_terms),
        "missing_terms": sorted(missing_terms),
        "missing_numbers": sorted(missing_numbers),
    }


def verify_investigation(
    investigation: dict,
    evidence: dict
) -> dict:
    """
    Verify supporting and contradictory observations
    against their original evidence sources.
    """

    verification_results = {}

    for field in [
        "supporting_evidence",
        "contradictory_evidence",
    ]:
        verified_items = []

        for item in investigation.get(field, []):
            source = item.get("source")
            observation = item.get("observation", "")

            if source not in ALLOWED_SOURCES:
                raise ValueError(
                    f"Invalid evidence source: {source}"
                )

            source_text = get_source_text(
                evidence,
                source
            )

            observation_result = verify_observation(
                observation,
                source_text
            )

            quote_result = verify_evidence_quote(
                item.get("evidence_quote", ""),
                source_text
            )

            if not quote_result["verified"]:
                verification = {
                    "status": "UNSUPPORTED",
                    "coverage": observation_result["coverage"],
                    "matched_terms": observation_result["matched_terms"],
                    "missing_terms": observation_result["missing_terms"],
                    "missing_numbers": observation_result["missing_numbers"],
                    "quote_verified": False,
                    "quote_reason": quote_result["reason"],
                }
            else:
                verification = {
                    **observation_result,
                    "quote_verified": True,
                    "quote_reason": quote_result["reason"],
                }

            verified_items.append({
                "source": source,
                "evidence_quote": item.get("evidence_quote", ""),
                "observation": observation,
                "verification": verification,
            })

        verification_results[field] = verified_items

    # Count verification results.
    all_items = (
        verification_results["supporting_evidence"]
        + verification_results["contradictory_evidence"]
    )

    supported = sum(
        item["verification"]["status"] == "SUPPORTED"
        for item in all_items
    )

    partially_supported = sum(
        item["verification"]["status"] == "PARTIALLY_SUPPORTED"
        for item in all_items
    )

    unsupported = sum(
        item["verification"]["status"] == "UNSUPPORTED"
        for item in all_items
    )

    total = len(all_items)

    # Only fully supported supporting observations
    # contribute source names to the verified list.
    # Each source is counted once, even if it contains
    # multiple diagnostic files or observations.
    verified_supporting_sources = list(dict.fromkeys(
        item["source"]
        for item in verification_results["supporting_evidence"]
        if item["verification"]["status"] == "SUPPORTED"
    ))

    # Overall verification decision.
    passed = (
        total > 0
        and unsupported == 0
        and partially_supported == 0
    )

    return {
        "passed": passed,
        "total_observations": total,
        "supported": supported,
        "partially_supported": partially_supported,
        "unsupported": unsupported,
        "verified_supporting_sources": verified_supporting_sources,
        "results": verification_results,
    }


def verify_metric_against_runbook(
    evidence: dict,
    metric_key: str = "database_connection_pool"
) -> dict:
    """
    Verify a metric against a threshold explicitly
    documented in the runbook.

    The observed value comes from metrics.
    The threshold comes from the runbook.
    """

    # 1. Retrieve the observed metric.
    metrics = evidence.get(
        "metrics", {}
    ).get("metrics", {})

    observed_value = metrics.get(metric_key)

    if observed_value is None:
        return {
            "check_performed": False,
            "reason": f"Metric '{metric_key}' not found.",
        }

    # 2. Retrieve the original runbook text.
    runbook_text = evidence.get(
        "runbook", {}
    ).get("raw_text", "")

    if not runbook_text:
        return {
            "check_performed": False,
            "reason": "Runbook content is unavailable.",
        }

    # 3. Extract the documented connection pool threshold.
    pattern = (
        r"connection pool utilization\s+"
        r"has exceeded\s+"
        r"(\d+(?:\.\d+)?)\s*percent"
    )

    match = re.search(
        pattern,
        runbook_text,
        re.IGNORECASE
    )

    if not match:
        return {
            "check_performed": False,
            "reason": "Connection pool threshold not found in runbook.",
        }

    threshold = float(match.group(1))

    # 4. Compare the values deterministically.
    observed_value = float(observed_value)
    exceeded = observed_value > threshold

    return {
        "check_performed": True,
        "metric": metric_key,
        "observed_value": observed_value,
        "threshold": threshold,
        "exceeded_threshold": exceeded,
        "comparison": f"{observed_value} > {threshold}",
        "verified": exceeded,
        "evidence": [
            {
                "source": "metrics",
                "quote": f"Database Connection Pool: {observed_value}",
            },
            {
                "source": "runbook",
                "quote": match.group(0),
            },
        ],
        "reason": (
            "Observed utilization exceeds the documented runbook threshold."
            if exceeded
            else "Observed utilization does not exceed the documented threshold."
        ),
    }
