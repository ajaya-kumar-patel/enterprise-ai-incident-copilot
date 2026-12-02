from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Runbooks directory
RUNBOOK_DIR = PROJECT_ROOT / "data" / "runbooks"


def read_runbook(runbook_file_name: str) -> dict:
    """
    Read an operational runbook from a text file.

    Args:
        runbook_file_name: Name of the runbook file.

    Returns:
        Dictionary containing:
        - filename
        - raw_text
    """

    # Validate filename
    if not runbook_file_name.endswith(".txt"):
        raise ValueError("Only .txt files are allowed")

    # Prevent directory traversal
    if Path(runbook_file_name).name != runbook_file_name:
        raise ValueError("Invalid runbook file path")

    # Construct file path
    file_path = RUNBOOK_DIR / runbook_file_name

    # Check file existence
    if not file_path.is_file():
        raise FileNotFoundError(
            f"Runbook not found: {runbook_file_name}"
        )

    # Read runbook contents
    with file_path.open("r", encoding="utf-8") as file:
        raw_text = file.read()

    # Return runbook information
    return {
        "filename": runbook_file_name,
        "raw_text": raw_text
    }
