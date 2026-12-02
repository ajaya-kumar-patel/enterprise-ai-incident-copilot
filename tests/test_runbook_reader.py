
from tools.runbook_reader import read_runbook


# Read the operational runbook
result = read_runbook("payment_database_runbook.txt")


print("Runbook File:", result["filename"])

print("\nRunbook Contents:")

print(result["raw_text"])
