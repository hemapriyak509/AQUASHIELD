
def detect_anomaly(ph, turbidity, temperature):
    """
    AQUASHIELD - Water Quality Anomaly Detection
    Rule-based classification for prototype readings.
    """

    alerts = []
    critical_alerts = []

    # 1. pH Level Analysis
    if ph < 6.5 or ph > 8.5:
        alerts.append("Abnormal pH level detected")

        if ph < 5.5 or ph > 9.5:
            critical_alerts.append("Critical pH level")

    # 2. Turbidity Analysis
    if turbidity > 5:
        alerts.append("High turbidity detected")

        if turbidity > 10:
            critical_alerts.append("Critical turbidity level")

    # 3. Temperature Analysis
    if temperature < 20 or temperature > 35:
        alerts.append("Abnormal water temperature detected")

        if temperature < 10 or temperature > 40:
            critical_alerts.append("Critical water temperature")

    # 4. Classification
    if critical_alerts:
        status = "CRITICAL"
        severity = "HIGH"

    elif alerts:
        status = "WARNING"
        severity = "MEDIUM"

    else:
        status = "NORMAL"
        severity = "LOW"

    return {
        "status": status,
        "is_anomaly": len(alerts) > 0,
        "severity": severity,
        "alerts": alerts if alerts else [
            "No abnormal readings detected"
        ],
        "critical_alerts": critical_alerts
    }


# Test AI Detection
if __name__ == "__main__":

    result = detect_anomaly(
        ph=7.2,
        turbidity=6.5,
        temperature=30
    )

    print("AQUASHIELD AI Detection Result")
    print("--------------------------------")
    print("Status:", result["status"])
    print("Severity:", result["severity"])
    print("Alerts:", result["alerts"])
    print("Critical Alerts:", result["critical_alerts"])
