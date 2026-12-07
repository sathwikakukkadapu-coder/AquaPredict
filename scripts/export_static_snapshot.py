"""
Export pre-computed real API snapshots and diagnostic plots into frontend/public/
so static CDN deployments (e.g. Vercel) render 100% real hydrological observations,
GeoJSON polygons, ML forecasts, and evaluation plots even without a separate Python server.
"""

import os
import sys
import json
import re
import math
import shutil
import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
sys.path.insert(0, BACKEND_DIR)

from app.services.data_service import data_service
from app.services.forecast_service import forecast_service
from app.config.settings import settings

OUT_API_DIR = os.path.join(BASE_DIR, "frontend", "public", "static-api")
OUT_PLOTS_DIR = os.path.join(BASE_DIR, "frontend", "public", "plots")


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(name).strip().lower()).strip("_")


def sanitize_json(obj):
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return obj
    if isinstance(obj, dict):
        return {k: sanitize_json(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [sanitize_json(v) for v in obj]
    return obj


def write_json(filename: str, payload):
    path = os.path.join(OUT_API_DIR, filename)
    clean = sanitize_json(payload)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(clean, f, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    size_kb = os.path.getsize(path) / 1024.0
    print(f"  [OK] {filename} ({size_kb:.1f} KB)")


def df_tail_records(filename: str, filter_col: str = None, filter_val: str = None, limit: int = 200):
    df = data_service._read_csv(filename)
    if df.empty:
        return []
    if filter_col and filter_val:
        df = df[df[filter_col].astype(str).str.lower() == filter_val.lower()]
    if limit:
        df = df.tail(limit)
    df = df.astype(object).where(pd.notnull(df), None)
    return df.to_dict(orient="records")


def main():
    os.makedirs(OUT_API_DIR, exist_ok=True)
    os.makedirs(OUT_PLOTS_DIR, exist_ok=True)

    print("Exporting static API snapshots to:", OUT_API_DIR)

    # 1. Core global endpoints
    write_json("health.json", {
        "status": "ok",
        "version": "1.0.0",
        "service": "AquaPredict Intelligence API (Static Snapshot Mode)",
        "study_region": "Telangana, India"
    })
    write_json("districts.json", data_service.get_districts())
    write_json("districts_geojson.json", data_service.get_district_geojson())
    write_json("water_stress.json", data_service.get_water_stress())
    write_json("satellite_observations.json", data_service.get_satellite_observations())
    write_json("satellite_water_extent.json", data_service.get_satellite_water_extent_geojson())
    write_json("models_metrics.json", data_service.get_model_laboratory_metrics())
    write_json("data_quality.json", data_service.get_data_quality_report())

    stations = data_service.get_reservoir_stations_list()
    write_json("reservoirs_stations.json", stations)

    # Default global tails
    write_json("rainfall_all.json", df_tail_records("rainfall_cleaned.csv", limit=200))
    write_json("groundwater_all.json", df_tail_records("groundwater_cleaned.csv", limit=200))
    write_json("reservoirs_all.json", df_tail_records("reservoir_cleaned.csv", limit=200))

    # 2. District-level summaries, telemetry slices, and ML groundwater forecasts
    for dist in settings.STUDY_DISTRICTS:
        s = slugify(dist)
        write_json(f"dashboard_summary_{s}.json", data_service.get_dashboard_summary(district=dist))
        write_json(f"rainfall_{s}.json", df_tail_records("rainfall_cleaned.csv", "district", dist, limit=150))
        write_json(f"groundwater_{s}.json", df_tail_records("groundwater_cleaned.csv", "district", dist, limit=200))
        write_json(f"forecast_groundwater_{s}.json", forecast_service.forecast_groundwater(district=dist, quarters_ahead=4))

    # 3. Reservoir-station telemetry slices and ML reservoir forecasts
    for st in stations:
        s = slugify(st)
        write_json(f"reservoirs_{s}.json", df_tail_records("reservoir_cleaned.csv", "station", st, limit=200))
        write_json(f"forecast_reservoir_{s}.json", forecast_service.forecast_reservoir(station=st, days_ahead=60))

    # 4. Copy diagnostic & evaluation plots
    src_plots_dir = os.path.join(settings.REPORTS_DIR, "plots")
    if os.path.exists(src_plots_dir):
        for fname in os.listdir(src_plots_dir):
            if fname.lower().endswith((".png", ".jpg", ".jpeg", ".svg")):
                shutil.copy2(os.path.join(src_plots_dir, fname), os.path.join(OUT_PLOTS_DIR, fname))
                print(f"  [PLOT] copied {fname}")

    print("Static snapshot export complete!")


if __name__ == "__main__":
    main()
