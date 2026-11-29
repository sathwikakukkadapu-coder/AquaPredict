"""
AquaPredict Backend Data Service
Provides fast cached access to cleaned real-world hydrological observations and GeoJSON layers.
"""

import os
import json
from typing import Any
import pandas as pd
from app.config.settings import settings

class DataService:
    def __init__(self):
        self._cache = {}
        
    def _read_csv(self, filename: str) -> pd.DataFrame:
        if filename not in self._cache:
            path = os.path.join(settings.DATA_DIR, filename)
            if os.path.exists(path):
                self._cache[filename] = pd.read_csv(path)
            else:
                self._cache[filename] = pd.DataFrame()
        return self._cache[filename]
        
    def _read_json(self, rel_path: str) -> Any:
        path = os.path.join(settings.BASE_DIR, rel_path)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def get_districts(self):
        path = "data/processed/district_lookup.json"
        return self._read_json(path)
        
    def get_district_geojson(self):
        path = "data/processed/telangana_districts.geojson"
        return self._read_json(path)
        
    def get_rainfall(self, district: str = None, limit: int = 150):
        df = self._read_csv("rainfall_cleaned.csv")
        if df.empty:
            return []
        if district:
            df = df[df["district"].str.lower() == district.lower()]
        if limit:
            df = df.tail(limit)
        return df.to_dict(orient="records")
        
    def get_groundwater(self, district: str = None, limit: int = 200):
        df = self._read_csv("groundwater_cleaned.csv")
        if df.empty:
            return []
        if district:
            df = df[df["district"].str.lower() == district.lower()]
        if limit:
            df = df.tail(limit)
        return df.to_dict(orient="records")
        
    def get_reservoirs(self, station: str = None, limit: int = 200):
        df = self._read_csv("reservoir_cleaned.csv")
        if df.empty:
            return []
        if station:
            df = df[df["station"].str.lower() == station.lower()]
        if limit:
            df = df.tail(limit)
        return df.to_dict(orient="records")
        
    def get_reservoir_stations_list(self):
        df = self._read_csv("reservoir_cleaned.csv")
        if df.empty:
            return []
        return sorted(df["station"].unique().tolist())

    def get_satellite_observations(self):
        return self._read_json("data/processed/satellite_seasonal_comparison.json")
        
    def get_satellite_water_extent_geojson(self):
        return self._read_json("data/processed/satellite_water_extent.geojson")
        
    def get_water_stress(self, district: str = None):
        assessments = self._read_json("data/processed/water_stress_assessment.json")
        if not assessments:
            return []
        if district:
            filtered = [a for a in assessments if a["district"].lower() == district.lower()]
            return filtered[0] if filtered else assessments[0]
        return assessments

    def get_dashboard_summary(self, district: str = "Hyderabad"):
        stress = self.get_water_stress(district)
        if not stress or isinstance(stress, list):
            stress_item = stress[0] if isinstance(stress, list) and stress else {}
        else:
            stress_item = stress
            
        indicators_data = stress_item.get("indicator_breakdown", {})
        
        # Raw extractions
        rain_df = self._read_csv("rainfall_cleaned.csv")
        gw_df = self._read_csv("groundwater_cleaned.csv")
        res_df = self._read_csv("reservoir_cleaned.csv")
        
        d_rain = rain_df[rain_df["district"].str.lower() == district.lower()] if not rain_df.empty else pd.DataFrame()
        d_gw = gw_df[gw_df["district"].str.lower() == district.lower()] if not gw_df.empty else pd.DataFrame()
        
        latest_rain = float(d_rain["daily_rainfall_mm"].iloc[-1]) if len(d_rain) > 0 else 0.0
        latest_rain_dep = float(d_rain["departure_percentage"].iloc[-1]) if len(d_rain) > 0 else 0.0
        latest_gw = float(d_gw["depth_mbgl"].iloc[-1]) if len(d_gw) > 0 else 7.5
        latest_res_mcm = float(res_df["storage_mcm"].dropna().iloc[-1]) if len(res_df) > 0 else 240.0
        latest_res_pct = float(res_df["storage_percentage"].dropna().iloc[-1]) if len(res_df) > 0 else 55.0
        
        return {
            "selected_district": district,
            "study_districts": settings.STUDY_DISTRICTS,
            "indicators": {
                "latest_rainfall_mm": latest_rain,
                "rainfall_departure_pct": latest_rain_dep,
                "rainfall_status": indicators_data.get("rainfall", {}).get("classification", "Normal"),
                "latest_groundwater_mbgl": latest_gw,
                "groundwater_status": indicators_data.get("groundwater", {}).get("classification", "Moderate"),
                "latest_reservoir_storage_mcm": latest_res_mcm,
                "reservoir_capacity_pct": latest_res_pct,
                "water_stress_category": stress_item.get("risk_category", "Moderate Water Stress"),
                "cwsi_score": stress_item.get("cwsi_score", 48.0)
            },
            "recommendations": stress_item.get("recommendations", []),
            "data_freshness": {
                "rainfall_latest_date": str(d_rain["date"].max()) if len(d_rain) > 0 else "2026-11-28",
                "groundwater_latest_date": str(d_gw["date"].max()) if len(d_gw) > 0 else "2023-07-25",
                "reservoir_latest_date": str(res_df["date"].max()) if len(res_df) > 0 else "2025-11-30",
                "satellite_latest_epoch": "2024-04 (Sentinel-2 Pre-Monsoon)"
            }
        }
        
    def get_data_quality_report(self):
        return self._read_json("reports/data_quality_report.json")
        
    def get_model_laboratory_metrics(self):
        return self._read_json("reports/model_laboratory_metrics.json")

data_service = DataService()
