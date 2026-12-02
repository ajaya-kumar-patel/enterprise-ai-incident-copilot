from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Metrics directory
METRICS_DIR = PROJECT_ROOT / "data" / "metrics"


# Thresholds for detecting unusual metrics
METRIC_THRESHOLDS = {
    "cpu_utilization": 80,
    "memory_utilization": 80,
    "api_response_time": 1000,
    "error_rate": 5,
    "database_connection_pool": 80
}


def read_metrics(metrics_file_name: str) -> dict:
    """
    Read application metrics from a text file.

    Args:
        metrics_file_name: Name of the metrics file.

    Returns:
        Dictionary containing:
        - filename
        - metrics
        - abnormal_metrics
    """

    # Validate filename
    if not metrics_file_name.endswith(".txt"):
        raise ValueError("Only .txt files are allowed")

    # Construct file path
    file_path = METRICS_DIR / metrics_file_name

    # Ensure the file is inside METRICS_DIR
    if file_path.resolve().parent != METRICS_DIR.resolve():
        raise ValueError("Invalid metrics file path")

    # Check file existence
    if not file_path.is_file():
        raise FileNotFoundError(
            f"Metrics file not found: {metrics_file_name}"
        )

    metrics = {}

    # Read and parse metrics
    with file_path.open("r", encoding="utf-8") as file:

        for line in file:

            line = line.strip()

            # Skip empty lines
            if not line:
                continue

            # Validate metric format
            if ":" not in line:
                raise ValueError(f"Invalid metric entry: {line}")

            # Split metric name and value
            metric_name, metric_value = line.split(":", 1)

            # Normalize metric name
            metric_name = (
                metric_name.strip()
                .lower()
                .replace(" ", "_")
            )

            # Convert value to float
            try:
                metric_value = float(metric_value.strip())
            except ValueError:
                raise ValueError(
                    f"Invalid value for metric: {metric_name}"
                )

            metrics[metric_name] = metric_value

    # Identify abnormal metrics
    abnormal_metrics = {}

    for metric_name, metric_value in metrics.items():

        threshold = METRIC_THRESHOLDS.get(metric_name)

        if threshold is not None and metric_value > threshold:

            abnormal_metrics[metric_name] = {
                "value": metric_value,
                "threshold": threshold
            }

    # Return structured metrics
    return {
        "filename": metrics_file_name,
        "metrics": metrics,
        "abnormal_metrics": abnormal_metrics
    }
