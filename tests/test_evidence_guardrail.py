
from guardrails.evidence_guardrail import (
    validate_evidence_bundle
)


# Simulated evidence bundle for our active incident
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


result = validate_evidence_bundle(evidence)

print("EVIDENCE GUARDRAIL TEST")
print("=" * 50)

print("Passed:", result["passed"])
print("Missing Sources:", result["missing_sources"])
print("Warnings:", result["warnings"])

print(
    "Evidence Sources Available:",
    result["evidence_sources_available"],
    "/",
    result["total_required_sources"]
)

print("\nTESTING MISSING EVIDENCE")
print("=" * 50)

incomplete_evidence = {
    "incident": evidence["incident"],
    "logs": evidence["logs"]
}

result = validate_evidence_bundle(incomplete_evidence)

print("Passed:", result["passed"])
print("Missing Sources:", result["missing_sources"])
