"""
AquaPredict Automated Test Suite - Phase 1 Verification
Tests raw dataset presence, schemas, data integrity, and quality report generation.
"""

import os
import json
import pandas as pd
import pytest

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
REPORT_DIR = os.path.join(BASE_DIR, "reports")

STUDY_DISTRICTS = ["HYDERABAD", "RANGAREDDY", "M. MALKAJGIRI", "SANGAREDDY", "SIDDIPET"]

def test_raw_files_exist():
    expected_files = [
        "rainfall_districtwise_daily_imd.csv",
        "groundwater_1991_2020.csv",
        "groundwater_2021_2025.csv",
        "reservoir_storage.csv",
        "district_geojson_extracted/district_nwic.GeoJSON"
    ]
    for rel_path in expected_files:
        full_path = os.path.join(RAW_DIR, rel_path)
        assert os.path.exists(full_path), f"File missing: {rel_path}"
        assert os.path.getsize(full_path) > 10000, f"File too small or empty: {rel_path}"

def test_rainfall_schema_and_values():
    path = os.path.join(RAW_DIR, "rainfall_districtwise_daily_imd.csv")
    df = pd.read_csv(path, nrows=50)
    required_cols = ["State", "District", "Date", "Daily Actual", "Daily Normal"]
    for col in required_cols:
        assert col in df.columns, f"Rainfall dataset missing column: {col}"

def test_groundwater_schema_and_coordinates():
    path = os.path.join(RAW_DIR, "groundwater_1991_2020.csv")
    df = pd.read_csv(path, nrows=50)
    required_cols = [
        "Station", "State", "District", "Latitude", "Longitude",
        "Data Acquisition Time", "Groundwater Level Quarterly Manual (meter)"
    ]
    for col in required_cols:
        assert col in df.columns, f"Groundwater dataset missing column: {col}"
    # Verify coordinates are numeric and in valid India range (Lat 15-20, Lon 77-82)
    assert (df["Latitude"] >= 15.0).all() and (df["Latitude"] <= 21.0).all()
    assert (df["Longitude"] >= 76.0).all() and (df["Longitude"] <= 82.0).all()

def test_reservoir_schema_and_units():
    path = os.path.join(RAW_DIR, "reservoir_storage.csv")
    df = pd.read_csv(path, nrows=50)
    required_cols = [
        "Station", "State", "District", "Basin", "Data Acquisition Time",
        "Manual Daily Reservoir storage (mcm)"
    ]
    for col in required_cols:
        assert col in df.columns, f"Reservoir dataset missing column: {col}"

def test_geojson_boundary_integrity():
    path = os.path.join(RAW_DIR, "district_geojson_extracted", "district_nwic.GeoJSON")
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert data.get("type") == "FeatureCollection"
    features = data.get("features", [])
    assert len(features) >= 700, "GeoJSON should contain India district polygons"
    
    # Check 33 Telangana districts
    ts_dists = set()
    for f in features:
        props = f.get("properties", {})
        st = str(props.get("state_name", props.get("state", ""))).lower()
        if "telangana" in st:
            ts_dists.add(str(props.get("district", "")).strip())
    assert len(ts_dists) == 33, f"Expected 33 Telangana districts, found {len(ts_dists)}"

def test_data_quality_report_generated():
    json_path = os.path.join(REPORT_DIR, "data_quality_report.json")
    md_path = os.path.join(REPORT_DIR, "DATA_QUALITY_REPORT.md")
    assert os.path.exists(json_path), "Machine-readable quality report missing"
    assert os.path.exists(md_path), "Human-readable markdown quality report missing"
    
    with open(json_path, "r") as f:
        rep = json.load(f)
    assert rep.get("project") == "AquaPredict"
    assert "rainfall" in rep.get("datasets", {})
    assert "groundwater" in rep.get("datasets", {})
    assert "reservoir" in rep.get("datasets", {})
