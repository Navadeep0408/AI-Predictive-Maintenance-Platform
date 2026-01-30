import random

def get_fake_telemetry_stream():
    vehicles = [101, 102, 103, 104]
    engine_temps = [85, 90, 95, 112, 120, 130]
    battery_voltages = [12.6, 12.3, 11.8, 11.4, 11.0]
    mileages = [45000, 90000, 160000, 200000]
    error_codes = [None, "P0420", "P0300", "P0117"]

    data = []
    for _ in range(12):
        data.append({
            "vehicle_id": random.choice(vehicles),
            "engine_temp": random.choice(engine_temps),
            "battery_voltage": random.choice(battery_voltages),
            "mileage": random.choice(mileages),
            "error_code": random.choice(error_codes),
        })
    return data
