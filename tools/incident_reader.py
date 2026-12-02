from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Active incidents directory
ACTIVE_INCIDENT_DIR = (PROJECT_ROOT / "data" / "incidents" / "active")


def read_incident(incident_id: str) -> dict:
    """
    Read an active incident from its text file.

    Args:
        incident_id: Unique incident identifier.
                     Example: INC-1001

    Returns:
        Dictionary containing incident ID and raw text.

    Raises:
        ValueError: If incident ID is invalid.
        FileNotFoundError: If the incident file doesn't exist.
    """

    # Validate incident ID
    if not incident_id.startswith("INC-"):
        raise ValueError("Invalid incident ID")

    # Construct file path
    file_path = ACTIVE_INCIDENT_DIR / f"incident_{incident_id.split('-')[1]}.txt"

    # Check whether the file exists
    if not file_path.is_file():
        raise FileNotFoundError(
            f"Incident not found: {incident_id}"
        )

    # Read file contents
    with file_path.open("r", encoding="utf-8") as file:
        raw_text = file.read()

    # Return incident information
    return {
        "incident_id": incident_id,
        "raw_text": raw_text
    }
