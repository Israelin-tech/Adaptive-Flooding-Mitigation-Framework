from datetime import datetime, timezone

SMART_CONTRACT_TEMPLATES = {
    "HIGH": "HighSeverityMitigationTemplate",
    "MEDIUM": "ServiceContinuityAdjustmentTemplate",
    "LOW": "IncidentLoggingTemplate"
}

def execute_remediation(result, observation):
    severity = result["severity"]
    if severity == "HIGH":
        action = "SIMULATED_BLOCK_SOURCE_IP_OR_RATE_LIMIT"
    elif severity == "MEDIUM":
        action = "SIMULATED_ADJUST_CONFIGURATION"
    elif severity == "LOW":
        action = "SIMULATED_LOG_FOR_REVIEW"
    else:
        action = "NO_REMEDIATION_REQUIRED"
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "source_ip": observation.get("source_ip", "unknown"),
        "severity": severity,
        "action": action,
        "smart_contract_template": SMART_CONTRACT_TEMPLATES.get(severity, "None"),
        "execution_point": "simulated_cloud_security_gateway",
        "simulated_only": True
    }
