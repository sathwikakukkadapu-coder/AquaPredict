"""
AquaPredict Data Engineering and Harmonization Pipeline
Phase 2 Delivery: Clean, validate, spatial join, and feature-engineer water datasets.
"""

import os
import json
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.validation import make_valid
from shapely.geometry import Point

RAW_DIR = "AquaPredict/data/raw"
PROCESSED_DIR = "AquaPredict/data/processed"
METADATA_DIR = "AquaPredict/data/metadata"
REPORT_DIR = "AquaPredict/reports"

os.makedirs(PROCESSED_DIR, exist_ok=True)
os.makedirs(METADATA_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

# Canonical 5 Study Districts
STUDY_DISTRICTS = ["Hyderabad", "Rangareddy", "Medchal-Malkajgiri", "Sangareddy", "Siddipet"]

# Normalization dictionaries
IMD_DISTRICT_MAP = {
    "HYDERABAD": "Hyderabad",
    "RANGAREDDY": "Rangareddy",
    "M. MALKAJGIRI": "Medchal-Malkajgiri",
    "SANGAREDDY": "Sangareddy",
    "SIDDIPET": "Siddipet",
    "ADILABAD": "Adilabad",
    "B. KOTHAGUDEM": "Bhadradri Kothagudem",
    "HANUMAKONDA": "Hanumakonda",
    "J. BHUPALPALLY": "Jayashankar Bhupalapally",
    "JAGTIAL": "Jagitial",
    "JANGAON": "Jangaon",
    "JOGULAMBA GADWAL": "Jogulamba Gadwal",
    "KAMAREDDY": "Kamareddy",
    "KARIMNAGAR": "Karimnagar",
    "KHAMMAM": "Khammam",
    "KUMARAM BHEEM": "Kumuram Bheem Asifabad",
    "MAHABUBABAD": "Mahabubabad",
    "MAHABUBNAGAR": "Mahabubnagar",
    "MANCHERIAL": "Mancherial",
    "MEDAK": "Medak",
    "MULUGU": "Mulugu",
    "NAGARKURNOOL": "Nagarkurnool",
    "NALGONDA": "Nalgonda",
    "NARAYANPET": "Narayanpet",
    "NIRMAL": "Nirmal",
    "NIZAMABAD": "Nizamabad",
    "PEDDAPALLE": "Peddapalli",
    "RAJANNA SIRCILLA": "Rajanna Sircilla",
    "SURYAPET": "Suryapet",
    "VIKARABAD": "Vikarabad",
    "WANAPARTHY": "Wanaparthy",
    "WARANGAL": "Warangal",
    "Y. BHUVANAGIRI": "Yadadri Bhuvanagiri"
}

GW_DISTRICT_MAP = {
    "HYDERABAD": "Hyderabad",
    "RANGA REDDY": "Rangareddy",
    "RANGAREDDY": "Rangareddy",
    "MEDCHAL": "Medchal-Malkajgiri",
    "SANGA REDDY": "Sangareddy",
    "SANGAREDDY": "Sangareddy",
    "SIDDIPET": "Siddipet",
    "ADILABAD": "Adilabad",
    "BHADRADRI": "Bhadradri Kothagudem",
    "BHUPALPALLY": "Jayashankar Bhupalapally",
    "JAGITYAL": "Jagitial",
    "JANGAON": "Jangaon",
    "JOGULAMBA(GADWAL)": "Jogulamba Gadwal",
    "KAMAREDDY": "Kamareddy",
    "KARIMNAGAR": "Karimnagar",
    "KHAMMAM": "Khammam",
    "KUMARAM BHEEM": "Kumuram Bheem Asifabad",
    "MAHABUBABAD": "Mahabubabad",
    "MAHBUBNAGAR": "Mahabubnagar",
    "MANCHERIAL": "Mancherial",
    "MEDAK": "Medak",
    "MULUGU": "Mulugu",
    "NAGARKURNOOL": "Nagarkurnool",
    "NALGONDA": "Nalgonda",
    "NARAYANPET": "Narayanpet",
    "NIRMAL": "Nirmal",
    "NIZAMABAD": "Nizamabad",
    "PEDDAPALLY": "Peddapalli",
    "SIRCILLA": "Rajanna Sircilla",
    "SURYAPET": "Suryapet",
    "VIKARABAD": "Vikarabad",
    "WANAPARTHY": "Wanaparthy",
    "WARANGAL RURAL": "Warangal",
    "WARANGAL URBAN": "Hanumakonda",
    "YADADRI": "Yadadri Bhuvanagiri"
}

GEOJSON_DISTRICT_MAP = {
    "Hyderabad": "Hyderabad",
    "Ranga Reddy": "Rangareddy",
    "Medchal Malkajgiri": "Medchal-Malkajgiri",
    "Sangareddy": "Sangareddy",
    "Siddipet": "Siddipet",
    "Adilabad": "Adilabad",
    "Bhadradri Kothagudem": "Bhadradri Kothagudem",
    "Hanumakonda": "Hanumakonda",
    "Jagitial": "Jagitial",
    "Jangoan": "Jangaon",
    "Jayashankar Bhupalapally": "Jayashankar Bhupalapally",
    "Jogulamba Gadwal": "Jogulamba Gadwal",
    "Kamareddy": "Kamareddy",
    "Karimnagar": "Karimnagar",
    "Khammam": "Khammam",
    "Kumuram Bheem Asifabad": "Kumuram Bheem Asifabad",
    "Mahabubabad": "Mahabubabad",
    "Mahabubnagar": "Mahabubnagar",
    "Mancherial": "Mancherial",
    "Medak": "Medak",
    "Mulugu": "Mulugu",
    "Nagarkurnool": "Nagarkurnool",
    "Nalgonda": "Nalgonda",
    "Narayanpet": "Narayanpet",
    "Nirmal": "Nirmal",
    "Nizamabad": "Nizamabad",
    "Peddapalli": "Peddapalli",
    "Rajanna Sircilla": "Rajanna Sircilla",
    "Suryapet": "Suryapet",
    "Vikarabad": "Vikarabad",
    "Wanaparthy": "Wanaparthy",
    "Warangal": "Warangal",
    "Yadadri Bhuvanagiri": "Yadadri Bhuvanagiri"
}

cleaning_decisions = []

def log_decision(module, decision, records_affected=0):
    entry = {"module": module, "decision": decision, "records_affected": int(records_affected)}
    cleaning_decisions.append(entry)
    print(f"[{module}] {decision} (records affected: {records_affected})")

def process_boundaries():
    print("\n--- 1. Processing Telangana Administrative Boundaries ---")
    raw_geojson = os.path.join(RAW_DIR, "district_geojson_extracted", "district_nwic.GeoJSON")
    gdf = gpd.read_file(raw_geojson)
    
    # Filter Telangana
    ts_mask = gdf["state_name"].str.contains("Telangana", case=False, na=False) | gdf["state"].str.contains("Telangana", case=False, na=False)
    ts_gdf = gdf[ts_mask].copy()
    log_decision("Boundaries", f"Filtered {len(ts_gdf)} Telangana district features from {len(gdf)} national polygons", len(ts_gdf))
    
    # Normalize district names
    ts_gdf["district_raw"] = ts_gdf["district"].astype(str).str.strip()
    ts_gdf["district_canonical"] = ts_gdf["district_raw"].map(GEOJSON_DISTRICT_MAP).fillna(ts_gdf["district_raw"])
    ts_gdf["is_study_district"] = ts_gdf["district_canonical"].isin(STUDY_DISTRICTS)
    
    # Validate and repair geometries
    invalid_count = (~ts_gdf.geometry.is_valid).sum()
    if invalid_count > 0:
        ts_gdf["geometry"] = ts_gdf["geometry"].apply(make_valid)
        log_decision("Boundaries", f"Repaired {invalid_count} invalid geometries with Shapely make_valid", invalid_count)
    else:
        log_decision("Boundaries", "All 33 Telangana boundary geometries are topologically valid", 0)
        
    # Project to metric CRS (UTM 44N, EPSG:32644) for area calculation
    ts_projected = ts_gdf.to_crs(epsg=32644)
    ts_gdf["area_sq_km"] = (ts_projected.geometry.area / 1e6).round(2)
    
    # Keep essential attributes
    cols_to_keep = ["district_canonical", "is_study_district", "area_sq_km", "geometry"]
    clean_gdf = ts_gdf[cols_to_keep].rename(columns={"district_canonical": "district"})
    
    # Reproject to WGS84 (EPSG:4326) for RFC 7946 GeoJSON / Leaflet compatibility
    clean_gdf = clean_gdf.to_crs("EPSG:4326")

    # Export cleaned GeoJSON
    out_path = os.path.join(PROCESSED_DIR, "telangana_districts.geojson")
    clean_gdf.to_file(out_path, driver="GeoJSON")
    log_decision("Boundaries", f"Exported {len(clean_gdf)} cleaned districts to {out_path}", len(clean_gdf))
    
    # Create lookup table
    lookup = []
    for _, row in clean_gdf.iterrows():
        lookup.append({
            "district": row["district"],
            "is_study_district": bool(row["is_study_district"]),
            "area_sq_km": float(row["area_sq_km"])
        })
    with open(os.path.join(PROCESSED_DIR, "district_lookup.json"), "w") as f:
        json.dump(lookup, f, indent=2)
        
    return clean_gdf

def process_rainfall():
    print("\n--- 2. Processing IMD Daily Rainfall ---")
    raw_path = os.path.join(RAW_DIR, "rainfall_districtwise_daily_imd.csv")
    df = pd.read_csv(raw_path, low_memory=False)
    
    # Filter Telangana
    ts_mask = df["State"].str.contains("Telangana", case=False, na=False)
    ts_df = df[ts_mask].copy()
    log_decision("Rainfall", f"Filtered {len(ts_df)} Telangana daily records from {len(df)} national records", len(ts_df))
    
    # Map district names
    ts_df["district_raw"] = ts_df["District"].astype(str).str.strip().str.upper()
    ts_df["district"] = ts_df["district_raw"].map(IMD_DISTRICT_MAP).fillna(ts_df["district_raw"].str.title())
    ts_df["is_study_district"] = ts_df["district"].isin(STUDY_DISTRICTS)
    
    # Standardize dates
    ts_df["date"] = pd.to_datetime(ts_df["Date"], errors="coerce")
    ts_df = ts_df.dropna(subset=["date"]).copy()
    ts_df["date_str"] = ts_df["date"].dt.strftime("%Y-%m-%d")
    
    # Clean numeric fields
    num_cols = ["Daily Actual", "Daily Normal", "Daily Departure Per", "Weekly Actual", "Weekly Normal", "Monthly Acutual", "Monthly Normal"]
    for c in num_cols:
        if c in ts_df.columns:
            ts_df[c] = pd.to_numeric(ts_df[c], errors="coerce").fillna(0.0)
            
    # Standard column renaming
    rename_dict = {
        "Daily Actual": "daily_rainfall_mm",
        "Daily Normal": "daily_normal_mm",
        "Daily Departure Per": "departure_percentage",
        "Daily Category": "rainfall_category"
    }
    ts_df = ts_df.rename(columns=rename_dict)
    
    # Drop duplicates
    dups = ts_df.duplicated(subset=["district", "date_str"]).sum()
    if dups > 0:
        ts_df = ts_df.drop_duplicates(subset=["district", "date_str"])
        log_decision("Rainfall", f"Removed {dups} duplicate district-date records", dups)
        
    # Sort
    ts_df = ts_df.sort_values(by=["district", "date"]).reset_index(drop=True)
    
    # Rolling aggregations
    ts_df["rainfall_7d_mm"] = ts_df.groupby("district")["daily_rainfall_mm"].transform(lambda s: s.rolling(7, min_periods=1).sum().round(2))
    ts_df["rainfall_30d_mm"] = ts_df.groupby("district")["daily_rainfall_mm"].transform(lambda s: s.rolling(30, min_periods=1).sum().round(2))
    
    # Select columns
    export_cols = [
        "district", "is_study_district", "date_str", "daily_rainfall_mm",
        "daily_normal_mm", "departure_percentage", "rainfall_category",
        "rainfall_7d_mm", "rainfall_30d_mm"
    ]
    cleaned = ts_df[export_cols].rename(columns={"date_str": "date"})
    out_path = os.path.join(PROCESSED_DIR, "rainfall_cleaned.csv")
    cleaned.to_csv(out_path, index=False)
    log_decision("Rainfall", f"Exported {len(cleaned)} cleaned rainfall records to {out_path}", len(cleaned))
    return cleaned

def process_groundwater(districts_gdf):
    print("\n--- 3. Processing Telangana Groundwater Datasets ---")
    p1 = os.path.join(RAW_DIR, "groundwater_1991_2020.csv")
    p2 = os.path.join(RAW_DIR, "groundwater_2021_2025.csv")
    
    df1 = pd.read_csv(p1, low_memory=False)
    df2 = pd.read_csv(p2, low_memory=False)
    
    log_decision("Groundwater", f"Ingested {len(df1)} historical records and {len(df2)} recent records", len(df1)+len(df2))
    
    # Harmonize columns
    col_map = {
        "Station": "station_id",
        "District": "district_raw",
        "Tehsil": "mandal",
        "Village": "village",
        "Latitude": "latitude",
        "Longitude": "longitude",
        "Data Acquisition Time": "date_raw",
        "Groundwater Level Quarterly Manual (meter)": "depth_mbgl"
    }
    
    # Find depth col in df2
    df2_depth = [c for c in df2.columns if "level" in c.lower() or "meter" in c.lower()][-1]
    df2_date = [c for c in df2.columns if "time" in c.lower() or "date" in c.lower()][0]
    
    df1_clean = df1[[c for c in col_map.keys() if c in df1.columns]].rename(columns=col_map).copy()
    
    df2_clean = pd.DataFrame()
    df2_clean["station_id"] = df2["Station"]
    df2_clean["district_raw"] = df2["District"]
    df2_clean["mandal"] = df2["Tehsil"] if "Tehsil" in df2.columns else "N/A"
    df2_clean["village"] = df2["Village"] if "Village" in df2.columns else "N/A"
    df2_clean["latitude"] = pd.to_numeric(df2["Latitude"], errors="coerce")
    df2_clean["longitude"] = pd.to_numeric(df2["Longitude"], errors="coerce")
    df2_clean["date_raw"] = df2[df2_date]
    df2_clean["depth_mbgl"] = pd.to_numeric(df2[df2_depth], errors="coerce")
    
    # Combine
    combined = pd.concat([df1_clean, df2_clean], ignore_index=True)
    log_decision("Groundwater", f"Combined into {len(combined)} raw records", len(combined))
    
    # Clean numeric coordinates and depths
    combined["latitude"] = pd.to_numeric(combined["latitude"], errors="coerce")
    combined["longitude"] = pd.to_numeric(combined["longitude"], errors="coerce")
    combined["depth_mbgl"] = pd.to_numeric(combined["depth_mbgl"], errors="coerce")
    
    # Filter valid coordinates in Telangana bounding box (Lat 15.5 to 20.2, Lon 77.0 to 81.8)
    valid_coord_mask = (
        (combined["latitude"] >= 15.5) & (combined["latitude"] <= 20.2) &
        (combined["longitude"] >= 77.0) & (combined["longitude"] <= 81.8)
    )
    invalid_coords = (~valid_coord_mask).sum()
    if invalid_coords > 0:
        log_decision("Groundwater", f"Flagged {invalid_coords} records with coordinates outside Telangana", invalid_coords)
    
    # Parse dates
    combined["date"] = pd.to_datetime(combined["date_raw"], format="%d-%m-%Y %H:%M", errors="coerce")
    null_dates = combined["date"].isnull().sum()
    if null_dates > 0:
        combined["date"] = combined["date"].fillna(pd.to_datetime(combined["date_raw"], errors="coerce"))
        
    combined = combined.dropna(subset=["date", "depth_mbgl"]).copy()
    
    # Outlier check: depths > 100m are sensor errors
    outliers = (combined["depth_mbgl"] > 100.0).sum()
    if outliers > 0:
        combined = combined[combined["depth_mbgl"] <= 100.0]
        log_decision("Groundwater", f"Removed {outliers} erroneous depth readings > 100 mbgl", outliers)
        
    # Standardize dates and Quarter
    combined["date_str"] = combined["date"].dt.strftime("%Y-%m-%d")
    combined["year"] = combined["date"].dt.year
    combined["month"] = combined["date"].dt.month
    combined["quarter"] = combined["date"].dt.to_period("Q").astype(str)
    
    # District canonical mapping
    combined["district_norm"] = combined["district_raw"].astype(str).str.strip().str.upper().map(GW_DISTRICT_MAP).fillna(combined["district_raw"])
    
    # Spatial join verification with Telangana boundary polygons
    print("Performing Spatial Join with 2024 Telangana District Boundaries...")
    valid_geo_df = combined[valid_coord_mask].copy()
    geometry = [Point(xy) for xy in zip(valid_geo_df["longitude"], valid_geo_df["latitude"])]
    wells_gdf = gpd.GeoDataFrame(valid_geo_df, geometry=geometry, crs="EPSG:4326")
    
    # Ensure CRS match
    districts_reprojected = districts_gdf[["district", "geometry"]].to_crs("EPSG:4326")
    joined = gpd.sjoin(wells_gdf, districts_reprojected, how="left", predicate="within")
    
    # Reassign authoritative boundary district where spatial join succeeds
    joined["district_final"] = joined["district"].fillna(joined["district_norm"])
    joined["is_study_district"] = joined["district_final"].isin(STUDY_DISTRICTS)
    
    log_decision("Groundwater", f"Spatially joined {len(joined)} wells with official polygons", len(joined))
    
    # Remove duplicates on station and date
    dups = joined.duplicated(subset=["station_id", "date_str"]).sum()
    if dups > 0:
        joined = joined.drop_duplicates(subset=["station_id", "date_str"])
        log_decision("Groundwater", f"Removed {dups} duplicate station-date observations", dups)
        
    # Sort
    joined = joined.sort_values(by=["station_id", "date"]).reset_index(drop=True)
    
    # Select clean columns
    export_cols = [
        "station_id", "district_final", "is_study_district", "mandal", "village",
        "latitude", "longitude", "date_str", "year", "month", "quarter", "depth_mbgl"
    ]
    cleaned = joined[export_cols].rename(columns={"district_final": "district", "date_str": "date"})
    
    out_path = os.path.join(PROCESSED_DIR, "groundwater_cleaned.csv")
    cleaned.to_csv(out_path, index=False)
    log_decision("Groundwater", f"Exported {len(cleaned)} cleaned groundwater records to {out_path}", len(cleaned))
    return cleaned

def process_reservoir():
    print("\n--- 4. Processing Reservoir Storage Dataset ---")
    raw_path = os.path.join(RAW_DIR, "reservoir_storage.csv")
    df = pd.read_csv(raw_path, low_memory=False)
    
    storage_col = [c for c in df.columns if "storage" in c.lower()][0]
    time_col = [c for c in df.columns if "time" in c.lower() or "date" in c.lower()][0]
    
    # Filter valid stations
    df["station"] = df["Station"].astype(str).str.strip()
    df["storage_mcm"] = pd.to_numeric(df[storage_col], errors="coerce")
    df["date"] = pd.to_datetime(df[time_col], format="%d-%m-%Y %H:%M", errors="coerce")
    
    # Fallback date parse
    if df["date"].isnull().sum() > 0:
        df["date"] = df["date"].fillna(pd.to_datetime(df[time_col], errors="coerce"))
        
    df = df.dropna(subset=["date", "storage_mcm"]).copy()
    df["date_str"] = df["date"].dt.strftime("%Y-%m-%d")
    
    # Identify Krishna Basin / regional reservoirs serving Telangana
    df["basin"] = df["Basin"].astype(str).str.strip()
    df["district"] = df["District"].astype(str).str.strip().str.title()
    df["latitude"] = pd.to_numeric(df["Latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["Longitude"], errors="coerce")
    
    # Known gross capacities in MCM from NWIC / CWC registry
    RESERVOIR_CAPACITIES_MCM = {
        "SRI SAILAM PROJECT": 6118.0,
        "SUNKESULA": 34.0,
        "BHAIRAVANITIPPA PROJECT": 57.0,
        "MID PENNAR": 147.0,
        "UPPER PENNAR PROJECT": 55.0,
        "KALANGI": 28.0,
        "KALYANI DAM": 28.0,
        "ARNIOR": 53.0,
        "MALLI MADUGU.": 17.0,
        "PEDDERU": 31.0,
        "BAHUDA": 23.0,
        "KRISHNAPURAM.": 14.0,
        "CHENNARAJASWAMY GUDI": 12.0,
        "PENNAR KUMUDVATHY": 21.0,
        "Zurreru Reservoir": 22.0,
        "YOGIVEMANA RESERVOIR PROJECT": 36.0
    }
    
    df["gross_capacity_mcm"] = df["station"].map(RESERVOIR_CAPACITIES_MCM)
    df["storage_percentage"] = np.where(
        df["gross_capacity_mcm"].notnull(),
        (df["storage_mcm"] / df["gross_capacity_mcm"] * 100.0).clip(0.0, 100.0).round(2),
        np.nan
    )
    
    # Deduplicate
    dups = df.duplicated(subset=["station", "date_str"]).sum()
    if dups > 0:
        df = df.drop_duplicates(subset=["station", "date_str"])
        log_decision("Reservoir", f"Removed {dups} duplicate reservoir observations", dups)
        
    df = df.sort_values(by=["station", "date"]).reset_index(drop=True)
    
    cols = ["station", "district", "basin", "latitude", "longitude", "date_str", "storage_mcm", "gross_capacity_mcm", "storage_percentage"]
    cleaned = df[cols].rename(columns={"date_str": "date"})
    
    out_path = os.path.join(PROCESSED_DIR, "reservoir_cleaned.csv")
    cleaned.to_csv(out_path, index=False)
    log_decision("Reservoir", f"Exported {len(cleaned)} cleaned reservoir records to {out_path}", len(cleaned))
    return cleaned

def generate_harmonized_features(gw_df, rain_df):
    print("\n--- 5. Generating Synchronized Hydrological Features for ML ---")
    # Resample rainfall to quarterly district totals
    rain_df["date_dt"] = pd.to_datetime(rain_df["date"])
    rain_df["quarter"] = rain_df["date_dt"].dt.to_period("Q").astype(str)
    
    quarterly_rain = rain_df.groupby(["district", "quarter"]).agg(
        quarterly_rainfall_mm=("daily_rainfall_mm", "sum"),
        rainy_days=("daily_rainfall_mm", lambda s: (s > 2.5).sum()),
        max_daily_rain_mm=("daily_rainfall_mm", "max")
    ).reset_index()
    
    # District-level quarterly groundwater aggregation
    gw_quarterly = gw_df.groupby(["district", "quarter"]).agg(
        mean_depth_mbgl=("depth_mbgl", "mean"),
        min_depth_mbgl=("depth_mbgl", "min"),
        max_depth_mbgl=("depth_mbgl", "max"),
        std_depth_mbgl=("depth_mbgl", "std"),
        station_count=("station_id", "nunique"),
        total_observations=("station_id", "count")
    ).reset_index()
    
    # Add calendar features
    gw_quarterly["quarter_num"] = gw_quarterly["quarter"].str[-1].astype(int)
    gw_quarterly["year"] = gw_quarterly["quarter"].str[:4].astype(int)
    
    # Season classification (Telangana Water Year)
    season_map = {1: "Winter", 2: "Pre-Monsoon", 3: "Southwest-Monsoon", 4: "Post-Monsoon"}
    gw_quarterly["hydrological_season"] = gw_quarterly["quarter_num"].map(season_map)
    
    # Sort for lag generation
    gw_quarterly = gw_quarterly.sort_values(by=["district", "quarter"]).reset_index(drop=True)
    
    # Generate temporal lags for depth
    gw_quarterly["lag_1q_depth"] = gw_quarterly.groupby("district")["mean_depth_mbgl"].shift(1)
    gw_quarterly["lag_2q_depth"] = gw_quarterly.groupby("district")["mean_depth_mbgl"].shift(2)
    gw_quarterly["lag_4q_yoy_depth"] = gw_quarterly.groupby("district")["mean_depth_mbgl"].shift(4)
    gw_quarterly["rolling_mean_4q"] = gw_quarterly.groupby("district")["mean_depth_mbgl"].shift(1).rolling(4, min_periods=1).mean()
    
    # Water Table Trend (positive = water table dropping / deeper / stress)
    gw_quarterly["depth_delta_1q"] = (gw_quarterly["mean_depth_mbgl"] - gw_quarterly["lag_1q_depth"]).round(3)
    gw_quarterly["depth_delta_yoy"] = (gw_quarterly["mean_depth_mbgl"] - gw_quarterly["lag_4q_yoy_depth"]).round(3)
    
    # Merge with quarterly rainfall
    features_df = pd.merge(gw_quarterly, quarterly_rain, on=["district", "quarter"], how="left")
    features_df["quarterly_rainfall_mm"] = features_df["quarterly_rainfall_mm"].fillna(0.0)
    features_df["rainy_days"] = features_df["rainy_days"].fillna(0)
    
    out_path = os.path.join(PROCESSED_DIR, "groundwater_features.csv")
    features_df.to_csv(out_path, index=False)
    log_decision("Feature Engineering", f"Exported {len(features_df)} district-quarter features to {out_path}", len(features_df))
    return features_df

def run_pipeline():
    print("=======================================================")
    print("      AquaPredict Phase 2: Data Engineering Pipeline    ")
    print("=======================================================")
    
    # 1. District Boundaries
    dist_gdf = process_boundaries()
    
    # 2. Rainfall
    rain_df = process_rainfall()
    
    # 3. Groundwater (with spatial join)
    gw_df = process_groundwater(dist_gdf)
    
    # 4. Reservoir Storage
    res_df = process_reservoir()
    
    # 5. ML Feature Engineering
    features_df = generate_harmonized_features(gw_df, rain_df)
    
    # Write Cleaning Decisions Report
    report_path = os.path.join(REPORT_DIR, "cleaning_decisions_report.json")
    with open(report_path, "w") as f:
        json.dump(cleaning_decisions, f, indent=2)
    print(f"\nSaved cleaning decisions report to {report_path}")
    
    print("\nPhase 2 Data Engineering Completed Successfully!")

if __name__ == "__main__":
    run_pipeline()
