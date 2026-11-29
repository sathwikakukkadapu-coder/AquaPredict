"""
AquaPredict Pydantic Data & Request Schemas
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class HealthResponse(BaseModel):
    status: str = "ok"
    version: str = "1.0.0"
    service: str = "AquaPredict Intelligence API"
    study_region: str = "Telangana, India"

class DistrictSummary(BaseModel):
    district: str
    is_study_district: bool
    area_sq_km: float

class IndicatorSummary(BaseModel):
    latest_rainfall_mm: float
    rainfall_departure_pct: float
    rainfall_status: str
    latest_groundwater_mbgl: float
    groundwater_status: str
    latest_reservoir_storage_mcm: float
    reservoir_capacity_pct: float
    water_stress_category: str
    cwsi_score: float

class DashboardSummary(BaseModel):
    selected_district: str
    study_districts: List[str]
    indicators: IndicatorSummary
    recommendations: List[Dict[str, Any]]
    data_freshness: Dict[str, str]

class SimulatorRequest(BaseModel):
    district: str = Field(default="Hyderabad", description="Target Telangana district")
    starting_storage_pct: float = Field(default=65.0, ge=10.0, le=100.0, description="Initial reservoir/buffer storage percentage")
    rainfall_change_pct: float = Field(default=-20.0, ge=-60.0, le=60.0, description="Simulated percentage change in monsoon inflow")
    demand_change_pct: float = Field(default=15.0, ge=-40.0, le=60.0, description="Simulated percentage change in water demand")
    duration_months: int = Field(default=12, ge=3, le=36, description="Simulation duration in months")

class ScenarioTimelinePoint(BaseModel):
    month: int
    month_name: str
    baseline_storage_pct: float
    simulated_storage_pct: float
    stress_storage_pct: float
    inflow_mcm: float
    demand_mcm: float
    evaporation_mcm: float

class SimulatorResponse(BaseModel):
    district: str
    parameters: Dict[str, Any]
    timeline: List[ScenarioTimelinePoint]
    metrics: Dict[str, Any]
    scientific_disclaimer: str = "Illustrative scenario simulation using physical mass-balance model. Not a weather or hydrological forecast."
