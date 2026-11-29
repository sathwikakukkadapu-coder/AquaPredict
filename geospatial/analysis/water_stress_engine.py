"""
AquaPredict Water Scarcity Risk Assessment & Recommendation Engine
Calculates the explainable Composite Water Scarcity Index (CWSI) across Telangana districts.
Combines 4 multi-source indicators: Rainfall Departure, Groundwater Depth, Reservoir Storage, and Satellite Water Extent.
"""

import os
import json
import pandas as pd
import numpy as np

PROCESSED_DIR = "AquaPredict/data/processed"
REPORTS_DIR = "AquaPredict/reports"
os.makedirs(REPORTS_DIR, exist_ok=True)

STUDY_DISTRICTS = ["Hyderabad", "Rangareddy", "Medchal-Malkajgiri", "Sangareddy", "Siddipet"]

def compute_water_stress_index():
    print("=== Computing Multi-Criteria Water Scarcity Index (CWSI) ===")
    
    # Load processed datasets
    rain_df = pd.read_csv(os.path.join(PROCESSED_DIR, "rainfall_cleaned.csv"))
    gw_df = pd.read_csv(os.path.join(PROCESSED_DIR, "groundwater_cleaned.csv"))
    res_df = pd.read_csv(os.path.join(PROCESSED_DIR, "reservoir_cleaned.csv"))
    sat_file = os.path.join(PROCESSED_DIR, "satellite_seasonal_comparison.json")
    
    with open(sat_file, "r") as f:
        sat_data = json.load(f)
    sat_districts = sat_data.get("district_seasonal_comparison", {})
    
    # Latest dates and metrics per study district
    district_assessments = []
    
    for district in STUDY_DISTRICTS:
        # 1. Rainfall Indicator
        d_rain = rain_df[rain_df["district"] == district]
        latest_rain_date = str(d_rain["date"].max())
        mean_departure = float(d_rain["departure_percentage"].tail(30).mean()) if len(d_rain) > 0 else 0.0
        tot_30d_rain = float(d_rain["daily_rainfall_mm"].tail(30).sum()) if len(d_rain) > 0 else 0.0
        
        # Rainfall scoring (0 = abundant, 100 = severe deficit)
        if mean_departure >= 20.0:
            rain_score = 10.0
            rain_label = "Excess (+20% or more)"
        elif mean_departure >= -19.0:
            rain_score = 30.0
            rain_label = "Normal (-19% to +19%)"
        elif mean_departure >= -59.0:
            rain_score = 65.0
            rain_label = "Deficient (-20% to -59%)"
        else:
            rain_score = 90.0
            rain_label = "Large Deficient (< -60%)"
            
        # 2. Groundwater Indicator
        d_gw = gw_df[gw_df["district"] == district]
        latest_gw_date = str(d_gw["date"].max())
        mean_gw_depth = float(d_gw["depth_mbgl"].tail(100).mean()) if len(d_gw) > 0 else 8.0
        
        # Depth scoring in mbgl
        if mean_gw_depth < 5.0:
            gw_score = 15.0
            gw_label = "Shallow / Safe (< 5 mbgl)"
        elif mean_gw_depth < 10.0:
            gw_score = 45.0
            gw_label = "Moderate Depth (5 - 10 mbgl)"
        elif mean_gw_depth < 18.0:
            gw_score = 75.0
            gw_label = "Deep / Stressed (10 - 18 mbgl)"
        else:
            gw_score = 95.0
            gw_label = "Critical Depletion (> 18 mbgl)"
            
        # 3. Reservoir Storage Indicator
        # Regional storage proxy (using Srisailam / Krishna Basin for Hyderabad/Rangareddy, or regional average)
        latest_res_date = str(res_df["date"].max())
        mean_res_pct = float(res_df["storage_percentage"].dropna().tail(100).mean())
        
        if mean_res_pct >= 70.0:
            res_score = 15.0
            res_label = "Adequate (> 70% capacity)"
        elif mean_res_pct >= 40.0:
            res_score = 40.0
            res_label = "Moderate (40% - 70% capacity)"
        elif mean_res_pct >= 20.0:
            res_score = 70.0
            res_label = "Low (20% - 40% capacity)"
        else:
            res_score = 90.0
            res_label = "Critical (< 20% capacity)"
            
        # 4. Satellite Water Spread Indicator
        sat_info = sat_districts.get(district, {})
        expansion_pct = sat_info.get("seasonal_expansion_pct", 15.0)
        wet_ha = sat_info.get("post_monsoon_wet_ha", 50.0)
        dry_ha = sat_info.get("pre_monsoon_dry_ha", 40.0)
        
        if expansion_pct >= 25.0:
            sat_score = 20.0
            sat_label = "Strong Seasonal Recharge (> +25%)"
        elif expansion_pct >= 10.0:
            sat_score = 40.0
            sat_label = "Moderate Recharge (10% - 25%)"
        elif expansion_pct >= 0.0:
            sat_score = 65.0
            sat_label = "Subdued Recharge (0% - 10%)"
        else:
            sat_score = 85.0
            sat_label = "Negative / Surface Contraction"
            
        # Weighted Composite Scoring
        # CWSI = 0.25 * Rain + 0.35 * GW + 0.25 * Res + 0.15 * Sat
        cwsi = round(0.25 * rain_score + 0.35 * gw_score + 0.25 * res_score + 0.15 * sat_score, 1)
        
        # Risk Category classification
        if cwsi < 35.0:
            risk_cat = "Low Water Stress"
            color_hex = "#10b981" # Green
            badge_class = "success"
        elif cwsi < 55.0:
            risk_cat = "Moderate Water Stress"
            color_hex = "#f59e0b" # Amber
            badge_class = "warning"
        elif cwsi < 75.0:
            risk_cat = "High Water Stress"
            color_hex = "#f97316" # Orange
            badge_class = "orange"
        else:
            risk_cat = "Critical Water Stress"
            color_hex = "#ef4444" # Red
            badge_class = "danger"
            
        # Recommendations Engine (rule-based with rationale)
        recs = []
        if rain_score >= 60.0:
            recs.append({
                "type": "Rainfall Alert",
                "severity": "High",
                "message": f"Precipitation departure is {mean_departure:+.1f}%. Intensify rainwater harvesting and municipal conservation."
            })
        if gw_score >= 60.0:
            recs.append({
                "type": "Groundwater Advisory",
                "severity": "Critical" if gw_score > 80 else "High",
                "message": f"Water table depth averages {mean_gw_depth:.2f} mbgl. Regulate deep borewell pumping and promote artificial recharge shafts."
            })
        if res_score >= 60.0:
            recs.append({
                "type": "Reservoir Management",
                "severity": "Medium",
                "message": f"Regional storage buffer is at {mean_res_pct:.1f}%. Prioritize drinking water allocation over non-essential industrial supply."
            })
        if sat_score >= 60.0:
            recs.append({
                "type": "Surface Water Surveillance",
                "severity": "Medium",
                "message": f"Satellite-observed surface water spread expanded by only {expansion_pct:.1f}%. Inspect siltation and feeder channel blockages."
            })
        if not recs:
            recs.append({
                "type": "System Status",
                "severity": "Low",
                "message": "Water indicators within seasonal operational norms. Continue scheduled telemetry monitoring."
            })
            
        district_assessments.append({
            "district": district,
            "cwsi_score": cwsi,
            "risk_category": risk_cat,
            "color_hex": color_hex,
            "badge_class": badge_class,
            "scientific_label": "Preliminary Screening Indicator (Multi-Criteria Hydrological Framework)",
            "indicator_breakdown": {
                "rainfall": {
                    "weight": 0.25,
                    "score": rain_score,
                    "raw_value": f"{mean_departure:+.1f}% departure (30d total: {tot_30d_rain:.1f} mm)",
                    "classification": rain_label,
                    "source_date": latest_rain_date
                },
                "groundwater": {
                    "weight": 0.35,
                    "score": gw_score,
                    "raw_value": f"{mean_gw_depth:.2f} mbgl",
                    "classification": gw_label,
                    "source_date": latest_gw_date
                },
                "reservoir": {
                    "weight": 0.25,
                    "score": res_score,
                    "raw_value": f"{mean_res_pct:.1f}% capacity",
                    "classification": res_label,
                    "source_date": latest_res_date
                },
                "satellite_water_extent": {
                    "weight": 0.15,
                    "score": sat_score,
                    "raw_value": f"{wet_ha:.1f} ha wet vs {dry_ha:.1f} ha dry ({expansion_pct:+.1f}%)",
                    "classification": sat_label,
                    "source_date": "2023-11-01"
                }
            },
            "recommendations": recs
        })
        
    out_json = os.path.join(PROCESSED_DIR, "water_stress_assessment.json")
    with open(out_json, "w") as f:
        json.dump(district_assessments, f, indent=2)
    print(f"Saved water stress assessment to {out_json}")
    return district_assessments

if __name__ == "__main__":
    compute_water_stress_index()
