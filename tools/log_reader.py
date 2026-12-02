from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
# Log directory
LOG_DIR = PROJECT_ROOT / "data" / "logs"


def read_logs(log_file_name: str) -> dict:
    """
    Read application logs from a text file.

    Args:
        log_file_name: Name of the log file.
                       Example: payment_api.log

    Returns:
        Dictionary containing:
        - filename
        - total log count
        - raw log entries
        - error logs
        - warning logs
    """

    # Validate filename
    if not log_file_name.endswith(".log"):
        raise ValueError("Only .log files are allowed")

    # Construct file path
    file_path = LOG_DIR / log_file_name

    # Ensure the file is inside LOG_DIR
    if file_path.resolve().parent != LOG_DIR.resolve():
        raise ValueError("Invalid log file path")

    # Check file existence
    if not file_path.is_file():
        raise FileNotFoundError(
            f"Log file not found: {log_file_name}"
        )

    # Read log contents
    with file_path.open("r", encoding="utf-8") as file:
        log_entries = [
            line.strip()
            for line in file
            if line.strip()
        ]

    # Extract ERROR logs
    error_logs = [
        log for log in log_entries
        if " ERROR " in log
    ]

    # Extract WARNING logs
    warning_logs = [
        log for log in log_entries
        if " WARNING " in log
    ]

    # Return log information
    return {
        "filename": log_file_name,
        "total_logs": len(log_entries),
        "error_logs": error_logs,
        "warning_logs": warning_logs,
        "raw_logs": log_entries
    }
