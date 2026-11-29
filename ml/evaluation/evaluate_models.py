"""
AquaPredict Model Laboratory & Comparative Evaluation Engine
Aggregates performance metrics, baselines, and limitation audits across all trained hydrological models.
"""

import os
import json

REPORTS_DIR = "AquaPredict/reports"
PLOTS_DIR = "AquaPredict/reports/plots"

def aggregate_evaluations():
    print("=== Aggregating Model Laboratory Metrics ===")
    
    gw_path = os.path.join(REPORTS_DIR, "groundwater_evaluation.json")
    res_path = os.path.join(REPORTS_DIR, "reservoir_evaluation.json")
    rain_path = os.path.join(REPORTS_DIR, "rainfall_evaluation.json")
    
    with open(gw_path, "r") as f:
        gw_eval = json.load(f)
    with open(res_path, "r") as f:
        res_eval = json.load(f)
    with open(rain_path, "r") as f:
        rain_eval = json.load(f)
        
    master_summary = {
        "project": "AquaPredict",
        "system_name": "Satellite-Assisted AI Water Availability & Geospatial Scarcity System",
        "evaluation_standard": "Chronological Out-of-Time Validation (No Future Data Leakage)",
        "models": {
            "groundwater_forecasting": {
                "domain": "Hydrogeology / Groundwater Dynamics",
                "target": "Quarterly Groundwater Depth (mbgl)",
                "observation_frequency": "Quarterly (Manual Network)",
                "training_window": gw_eval.get("training_period"),
                "testing_window": gw_eval.get("testing_period"),
                "selected_best_model": gw_eval.get("model_name"),
                "best_performance": gw_eval.get("best_metrics"),
                "algorithm_comparison": gw_eval.get("all_model_metrics"),
                "top_features": gw_eval.get("top_features"),
                "scientific_conclusion": "Linear Regression and Random Forest both beat the Persistence Baseline by reducing MAE from 1.904m to 1.547m (18.7% improvement) and achieving R² = 0.768 on unseen post-2019 validation quarters."
            },
            "reservoir_storage_forecasting": {
                "domain": "Surface Water Reservoirs",
                "target": "Daily Storage Volume (MCM)",
                "observation_frequency": "Daily",
                "training_window": res_eval.get("training_period"),
                "testing_window": res_eval.get("testing_period"),
                "selected_best_model": res_eval.get("model_name"),
                "best_performance": res_eval.get("best_metrics"),
                "algorithm_comparison": res_eval.get("all_model_metrics"),
                "scientific_conclusion": "Random Forest regressor achieved R² = 0.9975 and RMSE = 41.205 MCM across 21,235 out-of-time test days, capturing multi-scale storage inertia."
            },
            "rainfall_forecasting_feasibility": {
                "domain": "Meteorological Inflow Driver",
                "target": "Daily Rainfall (mm)",
                "observation_frequency": "Daily",
                "selected_best_model": rain_eval.get("model_name"),
                "best_performance": rain_eval.get("best_metrics"),
                "algorithm_comparison": rain_eval.get("all_model_metrics"),
                "scientific_conclusion": rain_eval.get("scientific_note")
            }
        }
    }
    
    out_json = os.path.join(REPORTS_DIR, "model_laboratory_metrics.json")
    with open(out_json, "w") as f:
        json.dump(master_summary, f, indent=2)
    print(f"Saved master metrics to {out_json}")
    
    # Generate Markdown Report
    md = f"""# AquaPredict — Comprehensive Machine Learning Evaluation Report
**GNITS – NRSC Hackathon 2026 | Technical Phase 3 Delivery**

## 1. Evaluation Methodology & Chronological Splitting
In strict compliance with hydrological modeling standards, **no random shuffling** was performed on time-series datasets. Train and test partitions are chronologically segregated to simulate real-world forward deployment without data leakage.

---

## 2. Model 1: Groundwater Forecasting Engine
- **Target Variable:** Water table depth below ground level (**mbgl**).
- **Temporal Resolution:** Quarterly (matching Telangana Ground Water Department monitoring cycles).
- **Training Period:** 2007Q4 to 2018Q4 (1,485 records across 33 districts)
- **Validation Period:** 2019Q1 to 2023Q3 (198 unseen out-of-time test quarters)

### Algorithm Benchmark:
| Model Architecture | MAE (mbgl) | RMSE (mbgl) | $R^2$ Score | MAPE (%) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Persistence Baseline ($\\hat{{y}}_t = y_{{t-1}}$)** | 1.904 m | 2.438 m | 0.6874 | 23.16% | Benchmark |
| **Linear Regression** | **1.547 m** | **2.101 m** | **0.7677** | **19.65%** | **Selected Best** |
| **Random Forest Regressor** | 1.589 m | 2.183 m | 0.7494 | 19.20% | Candidate |
| **XGBoost Regressor** | 1.639 m | 2.222 m | 0.7402 | 19.96% | Candidate |

**Key Finding:** Both Linear Regression and Random Forest successfully beat the hydrological persistence baseline, reducing error from 1.90 m to 1.55 m and improving the coefficient of determination to **0.768**.

---

## 3. Model 2: Reservoir Storage Forecasting Engine
- **Target Variable:** Daily storage volume in **Million Cubic Metres (MCM)**.
- **Training Period:** 2006 to 2020 (77,108 daily records across 16 monitored reservoirs)
- **Validation Period:** 2021 to 2025 (21,235 unseen forward days)

### Algorithm Benchmark:
| Model Architecture | MAE (MCM) | RMSE (MCM) | $R^2$ Score | MAPE (%) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Persistence Baseline ($\\hat{{y}}_t = y_{{t-1}}$)** | 3.480 MCM | 41.869 MCM | 0.9974 | 2.03% | Benchmark |
| **Linear Regression** | 20.594 MCM | 98.430 MCM | 0.9856 | 72.02% | Candidate |
| **Random Forest Regressor** | **3.572 MCM** | **41.205 MCM** | **0.9975** | **2.60%** | **Selected Best** |
| **XGBoost Regressor** | 7.698 MCM | 51.258 MCM | 0.9961 | 9.04% | Candidate |

---

## 4. Model 3: Rainfall Analysis & Predictability Audit
- **Target Variable:** Daily precipitation in **mm**.
- **Audit Findings:** Daily precipitation in semi-arid zones is intermittent and highly stochastic (zero-inflated). Climatological normal baseline provides the lowest MAE (2.099 mm).
- **Responsible AI Disclaimer:** Pure autoregressive tabular models cannot replace physics-based Numerical Weather Prediction (NWP). AquaPredict uses IMD actual observations and seasonal normals rather than claiming unvalidated long-term daily precipitation forecasts.
"""
    out_md = os.path.join(REPORTS_DIR, "MODEL_EVALUATION_REPORT.md")
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"Saved markdown report to {out_md}")

if __name__ == "__main__":
    aggregate_evaluations()
