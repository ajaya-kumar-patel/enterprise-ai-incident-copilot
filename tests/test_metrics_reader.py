
from tools.metrics_reader import read_metrics


# Read application metrics
result = read_metrics("payment_api_metrics.txt")


print("Metrics File:", result["filename"])

print("\nAll Metrics:")

for name, value in result["metrics"].items():
    print(f"{name}: {value}")


print("\nAbnormal Metrics:")

for name, details in result["abnormal_metrics"].items():

    print(
        f"{name}: {details['value']} "
        f"(Threshold: {details['threshold']})"
    )
