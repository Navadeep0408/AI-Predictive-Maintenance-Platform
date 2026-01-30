from pydantic import BaseModel

def load_model():
    """
    Placeholder for loading a trained model.
    For the prototype, we just return a dict indicating a rule-based model.
    """
    return {"version": "demo-rule-model"}

def predict_failure(model, telemetry: BaseModel):
    """
    Simple rule-based 'model':
    - Elevated risk if:
      * engine_temp > 110
      * or battery_voltage < 11.5
      * or mileage > 150000

    Returns:
      failure_risk: bool
      issue: str
      risk_score: float (0.0–1.0)
    """
    risk_reasons = []
    if telemetry.engine_temp > 110:
        risk_reasons.append("High engine temperature pattern detected")
    if telemetry.battery_voltage < 11.5:
        risk_reasons.append("Abnormal battery voltage pattern")
    if telemetry.mileage > 150000:
        risk_reasons.append("High mileage wear profile")

    failure_risk = len(risk_reasons) > 0
    issue = "; ".join(risk_reasons) if risk_reasons else "No significant anomaly detected"

    # Simple risk score: 0 if no issues, else 0.6 + 0.1 * number of triggers (capped at 0.95)
    if not failure_risk:
        risk_score = 0.05
    else:
        risk_score = min(0.95, 0.6 + 0.1 * len(risk_reasons))

    return failure_risk, issue, risk_score
