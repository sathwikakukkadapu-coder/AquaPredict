"""
AquaPredict Automated Test Suite - Phase 5 API Verification
Tests all 14 REST endpoints using FastAPI TestClient.
"""

import sys
import os
import pytest
from fastapi.testclient import TestClient

# Add backend directory to sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.main import app

client = TestClient(app)

def test_api_health():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert "AquaPredict" in data["service"]

def test_api_districts():
    res = client.get("/api/districts")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 33
    dists = {d["district"] for d in data}
    assert "Hyderabad" in dists
    assert "Rangareddy" in dists

def test_api_districts_geojson():
    res = client.get("/api/districts/geojson")
    assert res.status_code == 200
    data = res.json()
    assert data.get("type") == "FeatureCollection"
    assert len(data.get("features", [])) == 33

def test_api_dashboard_summary():
    res = client.get("/api/dashboard/summary?district=Hyderabad")
    assert res.status_code == 200
    data = res.json()
    assert data["selected_district"] == "Hyderabad"
    assert "indicators" in data
    assert "recommendations" in data
    assert "data_freshness" in data
    assert data["indicators"]["cwsi_score"] > 0

def test_api_rainfall():
    res = client.get("/api/rainfall?district=Hyderabad&limit=10")
    assert res.status_code == 200
    data = res.json()
    assert len(data) <= 10
    if data:
        assert data[0]["district"] == "Hyderabad"
        assert "daily_rainfall_mm" in data[0]

def test_api_groundwater():
    res = client.get("/api/groundwater?district=Hyderabad&limit=10")
    assert res.status_code == 200
    data = res.json()
    assert len(data) <= 10
    if data:
        assert data[0]["district"] == "Hyderabad"
        assert "depth_mbgl" in data[0]

def test_api_reservoirs():
    res = client.get("/api/reservoirs?limit=10")
    assert res.status_code == 200
    data = res.json()
    assert len(data) <= 10
    if data:
        assert "storage_mcm" in data[0]

def test_api_reservoir_stations():
    res = client.get("/api/reservoirs/stations")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 10
    assert "SRI SAILAM PROJECT" in data

def test_api_satellite():
    res_obs = client.get("/api/satellite/observations")
    assert res_obs.status_code == 200
    obs_data = res_obs.json()
    assert "epochs_timeline" in obs_data
    assert len(obs_data["epochs_timeline"]) >= 5

    res_ext = client.get("/api/satellite/water-extent")
    assert res_ext.status_code == 200
    ext_data = res_ext.json()
    assert ext_data.get("type") == "FeatureCollection"

def test_api_water_stress():
    res = client.get("/api/water-stress")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 5 # 5 study districts
    assert "cwsi_score" in data[0]
    assert "risk_category" in data[0]

def test_api_forecast_groundwater():
    res = client.get("/api/forecast/groundwater?district=Hyderabad&quarters_ahead=4")
    assert res.status_code == 200
    data = res.json()
    assert data["district"] == "Hyderabad"
    assert "forecast_horizons" in data
    assert len(data["forecast_horizons"]) == 4
    assert data["forecast_horizons"][0]["predicted_depth_mbgl"] > 0

def test_api_forecast_reservoir():
    res = client.get("/api/forecast/reservoir?station=SRI SAILAM PROJECT&days_ahead=15")
    assert res.status_code == 200
    data = res.json()
    assert data["station"] == "SRI SAILAM PROJECT"
    assert len(data["daily_projections"]) == 15

def test_api_models_metrics():
    res = client.get("/api/models/metrics")
    assert res.status_code == 200
    data = res.json()
    assert "models" in data
    assert "groundwater_forecasting" in data["models"]
    assert "reservoir_storage_forecasting" in data["models"]

def test_api_simulator_run():
    payload = {
        "district": "Hyderabad",
        "starting_storage_pct": 70.0,
        "rainfall_change_pct": -25.0,
        "demand_change_pct": 20.0,
        "duration_months": 12
    }
    res = client.post("/api/simulator/run", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["district"] == "Hyderabad"
    assert len(data["timeline"]) == 12
    assert "metrics" in data
    assert data["timeline"][0]["simulated_storage_pct"] > 0

def test_api_data_quality():
    res = client.get("/api/data-quality")
    assert res.status_code == 200
    data = res.json()
    assert data.get("project") == "AquaPredict"
