
from tools.log_reader import read_logs

from guardrails.evidence_grounding import (
    verify_evidence_quote
)


def test_evidence_quote():

    logs = read_logs("payment_api.log")

    source_text = "\n".join(
        logs["raw_logs"]
    )

    print("\nTEST 1: EXACT QUOTE")

    result = verify_evidence_quote(
        "Database connection timeout",
        source_text
    )

    print(result)

    assert result["verified"] is True

    print("\nTEST 2: CASE INSENSITIVE QUOTE")

    result = verify_evidence_quote(
        "database connection timeout",
        source_text
    )

    print(result)

    assert result["verified"] is True

    print("\nTEST 3: FABRICATED QUOTE")

    result = verify_evidence_quote(
        "Database authentication service unavailable",
        source_text
    )

    print(result)

    assert result["verified"] is False

    print("\nTEST 4: SHORT QUOTE")

    result = verify_evidence_quote(
        "Database",
        source_text
    )

    print(result)

    assert result["verified"] is False

    print("\nALL QUOTE VERIFICATION TESTS PASSED")


if __name__ == "__main__":
    test_evidence_quote()
