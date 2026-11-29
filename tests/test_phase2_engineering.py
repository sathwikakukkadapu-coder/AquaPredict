"""
AquaPredict Automated Test Suite - Phase 2 Verification
Tests processed datasets, spatial join integrity, district normalization, and engineered features.
"""

import os
import json
import pandas as pd
import geopandas as gpd
import pytest

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
REPORT_DIR = os.path.join(BASE_DIR, "reports")

STUDY_DISTRICTS = ["Hyderabad", "Rangareddy", "Medchal-Malkajgiri", "Sangareddy", "Siddipet"]

def test_processed_files_exist():
    expected_files = [
        "telangana_districts.geojson",
        "district_lookup.json",
        "rainfall_cleaned.csv",
        "groundwater_cleaned.csv",
        "reservoir_cleaned.csv",
        "groundwater_features.csv"
    ]
    for rel_path in expected_files:
        full_path = os.path.join(PROCESSED_DIR, rel_path)
        assert os.path.exists(full_path), f"Processed file missing: {rel_path}"
        assert os.path.getsize(full_path) > 100, f"File unexpectedly small: {rel_path}"

def test_telangana_districts_geojson():
    path = os.path.join(PROCESSED_DIR, "telangana_districts.geojson")
    gdf = gpd.read_file(path)
    assert len(gdf) == 33, f"Expected 33 Telangana districts, found {len(gdf)}"
    assert (gdf.geometry.is_valid).all(), "All geometries must be topologically valid"
    assert "district" in gdf.columns
    assert "area_sq_km" in gdf.columns
    assert (gdf["area_sq_km"] > 50).all(), "District area in sq km should be positive and realistic"
    
    # Check all study districts are present
    dist_names = set(gdf["district"])
    for sd in STUDY_DISTRICTS:
        assert sd in dist_names, f"Study district {sd} missing in cleaned GeoJSON"

def test_rainfall_cleaned():
    path = os.path.join(PROCESSED_DIR, "rainfall_cleaned.csv")
    df = pd.read_csv(path)
    assert len(df) > 3000
    assert not df["daily_rainfall_mm"].isnull().any()
    assert (df["daily_rainfall_mm"] >= 0).all()
    
    # Check date format YYYY-MM-DD
    pd.to_datetime(df["date"], format="%Y-%m-%d", errors="raise")
    
    # Check study districts presence
    dists = set(df["district"])
    for sd in STUDY_DISTRICTS:
        assert sd in dists, f"Study district {sd} missing in cleaned rainfall"

def test_groundwater_cleaned_and_spatial_join():
    path = os.path.join(PROCESSED_DIR, "groundwater_cleaned.csv")
    df = pd.read_csv(path)
    assert len(df) > 100000
    
    # Coordinates in Telangana
    assert (df["latitude"] >= 15.5).all() and (df["latitude"] <= 20.2).all()
    assert (df["longitude"] >= 77.0).all() and (df["longitude"] <= 81.8).all()
    
    # Depth range in mbgl
    assert (df["depth_mbgl"] >= -1.0).all() and (df["depth_mbgl"] <= 100.0).all()
    
    # Study districts
    study_recs = df[df["is_study_district"]]
    assert len(study_recs) > 20000, "Should have substantial records in study districts"
    for sd in STUDY_DISTRICTS:
        assert sd in set(df["district"]), f"Study district {sd} missing in cleaned groundwater"

def test_reservoir_cleaned():
    path = os.path.join(PROCESSED_DIR, "reservoir_cleaned.csv")
    df = pd.read_csv(path)
    assert len(df) > 50000
    assert "storage_mcm" in df.columns
    assert "storage_percentage" in df.columns
    assert (df["storage_mcm"] >= 0).all()
    
    # Percentages between 0 and 100
    valid_pcts = df["storage_percentage"].dropna()
    assert (valid_pcts >= 0.0).all() and (valid_pcts <= 100.0).all()

def test_groundwater_features():
    path = os.path.join(PROCESSED_DIR, "groundwater_features.csv")
    df = pd.read_csv(path)
    assert len(df) > 500
    expected_cols = [
        "district", "quarter", "mean_depth_mbgl", "hydrological_season",
        "lag_1q_depth", "lag_4q_yoy_depth", "quarterly_rainfall_mm"
    ]
    for c in expected_cols:
        assert c in df.columns, f"Feature column missing: {c}"

def test_cleaning_decisions_report():
    path = os.path.join(REPORT_DIR, "cleaning_decisions_report.json")
    assert os.path.exists(path)
    with open(path, "r") as f:
        decisions = json.load(f)
    assert len(decisions) >= 5
    modules = {d["module"] for d in decisions}
    assert "Boundaries" in modules
    assert "Rainfall" in modules
    assert "Groundwater" in modules
    assert "Reservoir" in modules
