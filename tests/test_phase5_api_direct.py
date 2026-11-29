"""
AquaPredict Direct API Unit Tests
Invokes FastAPI router functions directly without anyio portal blocking.
"""

import sys
import os
import pytest

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.api.endpoints import (
    get_health, get_districts, get_districts_geojson,
    get_dashboard_summary, get_rainfall, get_groundwater,
    get_reservoirs, get_reservoir_stations, get_satellite_observations,
    get_satellite_water_extent, get_water_stress,
    get_groundwater_forecast, get_reservoir_forecast,
    get_model_metrics, run_digital_twin_simulator, get_data_quality
)
from app.schemas.water_schemas import SimulatorRequest

def test_endpoint_health():
    res = get_health()
    assert res.status == "ok"
    assert "AquaPredict" in res.service

def test_endpoint_districts():
    res = get_districts()
    assert len(res) == 33
    dists = {d["district"] for d in res}
    assert "Hyderabad" in dists
    assert "Rangareddy" in dists

def test_endpoint_districts_geojson():
    res = get_districts_geojson()
    assert res.get("type") == "FeatureCollection"
    assert len(res.get("features", [])) == 33

def test_endpoint_dashboard_summary():
    res = get_dashboard_summary(district="Hyderabad")
    assert res["selected_district"] == "Hyderabad"
    assert res["indicators"]["cwsi_score"] > 0
    assert len(res["recommendations"]) >= 1

def test_endpoint_rainfall():
    res = get_rainfall(district="Hyderabad", limit=15)
    assert len(res) <= 15
    if res:
        assert res[0]["district"] == "Hyderabad"

def test_endpoint_groundwater():
    res = get_groundwater(district="Hyderabad", limit=15)
    assert len(res) <= 15
    if res:
        assert res[0]["district"] == "Hyderabad"

def test_endpoint_reservoirs():
    res = get_reservoirs(limit=10)
    assert len(res) <= 10
    stations = get_reservoir_stations()
    assert len(stations) >= 10

def test_endpoint_satellite():
    obs = get_satellite_observations()
    assert "epochs_timeline" in obs
    ext = get_satellite_water_extent()
    assert ext.get("type") == "FeatureCollection"

def test_endpoint_water_stress():
    res = get_water_stress()
    assert len(res) == 5
    res_hyd = get_water_stress(district="Hyderabad")
    assert res_hyd["district"] == "Hyderabad"

def test_endpoint_forecasts():
    gw = get_groundwater_forecast(district="Hyderabad", quarters_ahead=4)
    assert gw["district"] == "Hyderabad"
    assert len(gw["forecast_horizons"]) == 4

    res = get_reservoir_forecast(station="SRI SAILAM PROJECT", days_ahead=20)
    assert res["station"] == "SRI SAILAM PROJECT"
    assert len(res["daily_projections"]) == 20

def test_endpoint_simulator():
    req = SimulatorRequest(
        district="Hyderabad",
        starting_storage_pct=70.0,
        rainfall_change_pct=-25.0,
        demand_change_pct=15.0,
        duration_months=12
    )
    sim = run_digital_twin_simulator(req)
    assert sim.district == "Hyderabad"
    assert len(sim.timeline) == 12
    assert "minimum_storage_reached_pct" in sim.metrics

def test_endpoint_metadata():
    metrics = get_model_metrics()
    assert "models" in metrics
    dq = get_data_quality()
    assert dq.get("project") == "AquaPredict"
