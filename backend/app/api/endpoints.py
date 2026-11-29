"""
AquaPredict REST API Endpoints Router
Exposes validated hydrological, remote sensing, and machine learning inference endpoints.
"""

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Query, HTTPException
from app.schemas.water_schemas import (
    HealthResponse, DistrictSummary, DashboardSummary,
    SimulatorRequest, SimulatorResponse
)
from app.services.data_service import data_service
from app.services.forecast_service import forecast_service
from app.services.simulator_service import simulator_service

router = APIRouter()

@router.get("/health", response_model=HealthResponse)
def get_health():
    return HealthResponse()

@router.get("/districts", response_model=List[DistrictSummary])
def get_districts():
    return data_service.get_districts()

@router.get("/districts/geojson")
def get_districts_geojson():
    return data_service.get_district_geojson()

@router.get("/dashboard/summary", response_model=DashboardSummary)
def get_dashboard_summary(district: str = "Hyderabad"):
    dist_val = str(district.default if hasattr(district, 'default') else district)
    return data_service.get_dashboard_summary(district=dist_val)

@router.get("/rainfall")
def get_rainfall(
    district: Optional[str] = None,
    limit: int = 120
):
    dist_val = str(district.default if hasattr(district, 'default') else district) if district else None
    return data_service.get_rainfall(district=dist_val, limit=limit)

@router.get("/groundwater")
def get_groundwater(
    district: Optional[str] = None,
    limit: int = 150
):
    dist_val = str(district.default if hasattr(district, 'default') else district) if district else None
    return data_service.get_groundwater(district=dist_val, limit=limit)

@router.get("/reservoirs")
def get_reservoirs(
    station: Optional[str] = None,
    limit: int = 150
):
    st_val = str(station.default if hasattr(station, 'default') else station) if station else None
    return data_service.get_reservoirs(station=st_val, limit=limit)

@router.get("/reservoirs/stations", response_model=List[str])
def get_reservoir_stations():
    return data_service.get_reservoir_stations_list()

@router.get("/satellite/observations")
def get_satellite_observations():
    return data_service.get_satellite_observations()

@router.get("/satellite/water-extent")
def get_satellite_water_extent():
    return data_service.get_satellite_water_extent_geojson()

@router.get("/water-stress")
def get_water_stress(district: Optional[str] = None):
    dist_val = str(district.default if hasattr(district, 'default') else district) if district else None
    return data_service.get_water_stress(district=dist_val)

@router.get("/forecast/groundwater")
def get_groundwater_forecast(
    district: str = "Hyderabad",
    quarters_ahead: int = 4
):
    dist_val = str(district.default if hasattr(district, 'default') else district)
    return forecast_service.forecast_groundwater(district=dist_val, quarters_ahead=quarters_ahead)

@router.get("/forecast/reservoir")
def get_reservoir_forecast(
    station: str = "SRI SAILAM PROJECT",
    days_ahead: int = 30
):
    st_val = str(station.default if hasattr(station, 'default') else station)
    return forecast_service.forecast_reservoir(station=st_val, days_ahead=days_ahead)

@router.get("/models/metrics")
def get_model_metrics():
    return data_service.get_model_laboratory_metrics()

@router.post("/simulator/run", response_model=SimulatorResponse)
def run_digital_twin_simulator(request: SimulatorRequest):
    return simulator_service.run_simulation(request)

@router.get("/data-quality")
def get_data_quality():
    return data_service.get_data_quality_report()
