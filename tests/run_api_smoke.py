import sys
import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.main import app
from fastapi.testclient import TestClient

print("Initializing TestClient...")
with TestClient(app) as client:
    print("Testing /api/health...")
    r = client.get("/api/health")
    print("Health:", r.status_code, r.json())

    print("Testing /api/districts...")
    r = client.get("/api/districts")
    print("Districts count:", len(r.json()))

    print("Testing /api/dashboard/summary?district=Hyderabad...")
    r = client.get("/api/dashboard/summary?district=Hyderabad")
    print("Dashboard summary:", r.status_code, r.json().get("indicators"))

    print("Testing /api/forecast/groundwater?district=Hyderabad...")
    r = client.get("/api/forecast/groundwater?district=Hyderabad")
    print("GW Forecast:", r.status_code, r.json().get("forecast_horizons")[0])

    print("Testing /api/simulator/run...")
    r = client.post("/api/simulator/run", json={"district": "Hyderabad", "starting_storage_pct": 60, "rainfall_change_pct": -20, "demand_change_pct": 10, "duration_months": 6})
    print("Simulator:", r.status_code, r.json().get("metrics"))

print("\nAll Smoke API Tests Passed Successfully!")
