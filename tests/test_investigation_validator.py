
from guardrails.investigation_validator import (
    validate_investigation
)


# Complete evidence bundle
evidence = {

    "incident": {
        "incident_id": "INC-1001",
        "raw_text": "Payment API experiencing HTTP 500 errors."
    },

    "logs": {
        "total_logs": 10,
        "error_logs": [
            "Database connection timeout",
            "Payment transaction failed"
        ],
        "warning_logs": [
            "Connection pool utilization 98%"
        ]
    },

    "metrics": {
        "metrics": {
            "cpu_utilization": 95,
            "memory_utilization": 85,
            "error_rate": 35
        },
        "abnormal_metrics": {
            "cpu_utilization": 95,
            "memory_utilization": 85,
            "error_rate": 35
        }
    },

    "runbook": {
        "filename": "payment_database_runbook.txt",
        "raw_text": "Investigate database connections."
    },

    "historical_incidents": [
        {
            "filename": "incident_0915.txt",
            "score": 0.8133
        }
    ]
}


hypothesis = "Database connection pool exhaustion"


# TEST 1: Strong supporting evidence
print("TEST 1: COMPLETE EVIDENCE + HIGH CONFIDENCE")

result = validate_investigation(
    evidence=evidence,
    hypothesis=hypothesis,
    supporting_sources=[
        "logs",
        "metrics",
        "historical_incidents",
        "runbook"
    ]
)

print("Status:", result["investigation_status"])
print(
    "Confidence:",
    result["confidence_assessment"]["confidence_level"]
)
print("Human Review:", result["human_review_required"])


# TEST 2: Missing evidence
print("\nTEST 2: INCOMPLETE EVIDENCE")

incomplete_evidence = {
    "incident": evidence["incident"],
    "logs": evidence["logs"]
}

result = validate_investigation(
    evidence=incomplete_evidence,
    hypothesis=hypothesis,
    supporting_sources=["logs"]
)

print("Status:", result["investigation_status"])
print(
    "Missing Sources:",
    result["evidence_validation"]["missing_sources"]
)


# TEST 3: Complete evidence + low confidence
print("\nTEST 3: COMPLETE EVIDENCE + LOW CONFIDENCE")

result = validate_investigation(
    evidence=evidence,
    hypothesis=hypothesis,
    supporting_sources=["runbook"]
)

print("Status:", result["investigation_status"])
print(
    "Confidence:",
    result["confidence_assessment"]["confidence_level"]
)
