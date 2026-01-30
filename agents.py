from datetime import datetime, timedelta
import random

SERVICE_CENTERS = [
    {"id": 1, "name": "City Service Center", "location": "Central Business District"},
    {"id": 2, "name": "Highway Service Hub", "location": "Outer Ring Road"},
    {"id": 3, "name": "Northside Diagnostic Center", "location": "North Zone"},
]

def select_service_center():
    return random.choice(SERVICE_CENTERS)

def generate_appointment_time():
    base = datetime.now().replace(hour=10, minute=0, second=0, microsecond=0)
    return base + timedelta(days=1, minutes=random.choice([0, 30, 60, 90]))

def generate_rca_capa(prediction: dict):
    issue = prediction["predicted_issue"].lower()

    if "battery" in issue:
        return (
            "Issue Summary:\n"
            "Abnormal battery voltage pattern identified.\n\n"
            "Root Cause Analysis (RCA):\n"
            "- Possible alternator or battery degradation.\n\n"
            "Corrective and Preventive Actions (CAPA):\n"
            "- Inspect charging system and battery health.\n"
            "- Enhance quality checks for electrical subsystem."
        )
    elif "engine" in issue:
        return (
            "Issue Summary:\n"
            "High engine temperature trend detected.\n\n"
            "Root Cause Analysis (RCA):\n"
            "- Likely coolant flow inefficiency.\n\n"
            "Corrective and Preventive Actions (CAPA):\n"
            "- Inspect coolant pump, thermostat, and radiator.\n"
            "- Improve cooling module validation."
        )
    elif "mileage" in issue:
        return (
            "Issue Summary:\n"
            "High mileage wear condition.\n\n"
            "Root Cause Analysis (RCA):\n"
            "- Expected long-term component wear.\n\n"
            "Corrective and Preventive Actions (CAPA):\n"
            "- Perform periodic comprehensive maintenance."
        )

    return "No critical RCA/CAPA required."

def log_ueba_action(prediction: dict, ueba_store: list):
    now = datetime.utcnow().isoformat(timespec="seconds")
    if random.random() < 0.15:
        ueba_store.append({
            "timestamp": now,
            "agent_name": "MasterAgent",
            "action": "Attempted access to restricted dataset",
            "risk_level": "High",
            "details": "Blocked by UEBA controls."
        })
    else:
        ueba_store.append({
            "timestamp": now,
            "agent_name": "WorkerAgent-Scheduler",
            "action": "Created preventive maintenance appointment",
            "risk_level": "Low",
            "details": "Standard scheduling activity."
        })

def run_agent_cycle(prediction, appointments_store, ueba_store):
    if not prediction["failure_risk"]:
        return

    sc = select_service_center()
    appointment_time = generate_appointment_time()

    appointments_store.append({
        "vehicle_id": prediction["vehicle_id"],
        "service_center_name": sc["name"],
        "service_center_location": sc["location"],
        "scheduled_time": appointment_time.isoformat(timespec="minutes"),
        "status": "Booked",
        "rca_capa": generate_rca_capa(prediction),
    })

    log_ueba_action(prediction, ueba_store)
