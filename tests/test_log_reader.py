
from tools.log_reader import read_logs


# Read application logs
logs = read_logs("payment_api.log")


print("Log File:", logs["filename"])

print("Total Logs:", logs["total_logs"])

print("\nERROR LOGS:")

for log in logs["error_logs"]:
    print(log)

print("\nWARNING LOGS:")

for log in logs["warning_logs"]:
    print(log)
