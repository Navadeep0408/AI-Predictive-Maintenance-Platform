from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from ml_model import load_model, predict_failure
from agents import run_agent_cycle
from fake_data import get_fake_telemetry_stream

app = FastAPI(
    title="Agentic AI Predictive Maintenance Backend",
    description="Backend APIs for connected vehicle predictive maintenance prototype.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TelemetryIn(BaseModel):
    vehicle_id: int
    engine_temp: float
    battery_voltage: float
    mileage: float
    error_code: Optional[str] = None


class PredictionOut(BaseModel):
    vehicle_id: int
    failure_risk: bool
    predicted_issue: str
    timestamp: str
    risk_score: float


class AppointmentOut(BaseModel):
    vehicle_id: int
    service_center_name: str
    service_center_location: str
    scheduled_time: str
    status: str
    rca_capa: str


class UebaEventOut(BaseModel):
    timestamp: str
    agent_name: str
    action: str
    risk_level: str
    details: str


class TelemetryOut(BaseModel):
    timestamp: str
    vehicle_id: int
    engine_temp: float
    battery_voltage: float
    mileage: float
    error_code: Optional[str] = None


telemetry_store: list[dict] = []
prediction_store: list[dict] = []
appointments_store: list[dict] = []
ueba_store: list[dict] = []

ml_model = load_model()


@app.get("/")
def health_check():
    return {"status": "ok", "message": "Predictive Maintenance Backend is running."}


@app.post("/telemetry", response_model=PredictionOut)
def receive_telemetry(t: TelemetryIn):
    """
    Ingest a single telemetry snapshot for a vehicle,
    run failure prediction, trigger agent if needed.
    """
    now_iso = datetime.utcnow().isoformat(timespec="seconds")

    telemetry_store.append({
        "timestamp": now_iso,
        **t.dict()
    })

    failure_risk, issue, score = predict_failure(ml_model, t)

    prediction = {
        "vehicle_id": t.vehicle_id,
        "failure_risk": failure_risk,
        "predicted_issue": issue,
        "timestamp": now_iso,
        "risk_score": score,
    }
    prediction_store.append(prediction)

    run_agent_cycle(prediction, appointments_store, ueba_store)

    return prediction


@app.post("/simulate")
def simulate_data():
    """
    Simulate a batch of telemetry events to drive the demo.
    """
    simulated_data = get_fake_telemetry_stream()
    for record in simulated_data:
        receive_telemetry(TelemetryIn(**record))
    return {"status": "ok", "records_generated": len(simulated_data)}


@app.get("/dashboard/predictions", response_model=List[PredictionOut])
def get_predictions():
    return list(reversed(prediction_store))


@app.get("/dashboard/appointments", response_model=List[AppointmentOut])
def get_appointments():
    return appointments_store


@app.get("/dashboard/ueba", response_model=List[UebaEventOut])
def get_ueba():
    return list(reversed(ueba_store))


@app.get("/dashboard/telemetry", response_model=List[TelemetryOut])
def get_telemetry():
    """
    Raw telemetry points for engine temperature trend chart.
    """
    return telemetry_store


@app.post("/reset")
def reset_data():
    """
    Clear all in-memory data: telemetry, predictions, appointments, UEBA.
    """
    telemetry_store.clear()
    prediction_store.clear()
    appointments_store.clear()
    ueba_store.clear()
    return {"status": "reset"}


@app.post("/clear_ueba")
def clear_ueba():
    """
    Clear only UEBA logs.
    """
    ueba_store.clear()
    return {"status": "ueba_cleared"}

@app.post("/simulate_breakdown")
def simulate_breakdown():
    """
    Simulate a critical breakdown-like telemetry pattern for demo purposes.
    This sends a very high engine temperature + high mileage event for a
    dedicated demo vehicle ID.
    """
    demo = TelemetryIn(
        vehicle_id=999,          # dedicated demo vehicle
        engine_temp=135.0,       # extreme overheat
        battery_voltage=11.0,    # slightly low
        mileage=180000,          # high usage
        error_code="P0217",      # engine overtemp DTC (example)
    )
    prediction = receive_telemetry(demo)
    return {"status": "ok", "vehicle_id": demo.vehicle_id, "prediction": prediction}

