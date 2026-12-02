
from pathlib import Path


DATA_DIR = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "additional_evidence"
)


def read_additional_evidence(file_name: str) -> dict:
    """
    Read an additional diagnostic evidence file.
    """

    allowed_files = {
        "database_connections.txt",
        "slow_queries.txt"
    }

    if file_name not in allowed_files:
        raise ValueError(
            f"Unsupported evidence file: {file_name}"
        )

    file_path = DATA_DIR / file_name

    if not file_path.exists():
        raise FileNotFoundError(
            f"Evidence file not found: {file_path}"
        )

    raw_text = file_path.read_text(encoding="utf-8")

    return {
        "file_name": file_name,
        "raw_text": raw_text,
        "status": "collected"
    }
