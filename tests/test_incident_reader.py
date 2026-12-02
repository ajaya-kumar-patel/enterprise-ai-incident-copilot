from tools.incident_reader import read_incident


# Read an active incident
incident = read_incident("INC-1001")

# Display incident information
print("Incident ID:", incident["incident_id"])

print("\nIncident Details:")
print(incident["raw_text"])
