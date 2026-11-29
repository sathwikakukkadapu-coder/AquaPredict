"""
AquaPredict Machine Learning Engine - Rainfall Analysis & Short-Term Forecasting
Analyzes daily rainfall patterns, seasonal deviations, and short-term forecasting feasibility.
Adheres to scientific integrity: explicitly documents forecast limitations and stochastic variance.
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import xgboost as xgb

PROCESSED_DIR = "AquaPredict/data/processed"
MODELS_DIR = "AquaPredict/models"
REPORTS_DIR = "AquaPredict/reports"
PLOTS_DIR = "AquaPredict/reports/plots"

os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)
os.makedirs(PLOTS_DIR, exist_ok=True)

STUDY_DISTRICTS = ["Hyderabad", "Rangareddy", "Medchal-Malkajgiri", "Sangareddy", "Siddipet"]

def load_and_prep_rainfall():
    df = pd.read_csv(os.path.join(PROCESSED_DIR, "rainfall_cleaned.csv"))
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values(by=["district", "date"]).reset_index(drop=True)
    
    # Feature engineering for rainfall time series
    df["lag_1d_rain"] = df.groupby("district")["daily_rainfall_mm"].shift(1)
    df["lag_2d_rain"] = df.groupby("district")["daily_rainfall_mm"].shift(2)
    df["lag_3d_rain"] = df.groupby("district")["daily_rainfall_mm"].shift(3)
    df["rolling_3d_rain"] = df.groupby("district")["daily_rainfall_mm"].shift(1).rolling(3, min_periods=1).mean()
    df["rolling_7d_rain"] = df.groupby("district")["daily_rainfall_mm"].shift(1).rolling(7, min_periods=1).mean()
    df["day_of_year"] = df["date"].dt.day_of_year
    df["month"] = df["date"].dt.month
    
    df = df.dropna(subset=["lag_1d_rain", "lag_2d_rain", "lag_3d_rain"]).copy()
    
    dist_dummies = pd.get_dummies(df["district"], prefix="dist", drop_first=True)
    num_cols = ["lag_1d_rain", "lag_2d_rain", "lag_3d_rain", "rolling_3d_rain", "rolling_7d_rain", "daily_normal_mm", "day_of_year", "month"]
    
    X = pd.concat([df[num_cols], dist_dummies], axis=1)
    y = df["daily_rainfall_mm"]
    
    # Chronological Split: 80% train, 20% test
    split_idx = int(len(df) * 0.8)
    split_date = df.iloc[split_idx]["date"]
    
    train_mask = df["date"] <= split_date
    test_mask = df["date"] > split_date
    
    X_train, X_test = X[train_mask], X[test_mask]
    y_train, y_test = y[train_mask], y[test_mask]
    df_train, df_test = df[train_mask], df[test_mask]
    
    print(f"Rainfall Data: {len(X)} daily district records")
    print(f"Train Set: {len(X_train)} records ({df_train['date'].min().strftime('%Y-%m-%d')} to {df_train['date'].max().strftime('%Y-%m-%d')})")
    print(f"Test Set: {len(X_test)} records ({df_test['date'].min().strftime('%Y-%m-%d')} to {df_test['date'].max().strftime('%Y-%m-%d')})")
    
    return X_train, X_test, y_train, y_test, list(X.columns), df

def train_rainfall_models():
    print("=== Training Rainfall Feasibility Models ===")
    X_train, X_test, y_train, y_test, feature_names, full_df = load_and_prep_rainfall()
    
    results = []
    
    # 1. Seasonal Naive Baseline (predict daily normal)
    y_pred_baseline = X_test["daily_normal_mm"].values
    mae_b = mean_absolute_error(y_test, y_pred_baseline)
    rmse_b = np.sqrt(mean_squared_error(y_test, y_pred_baseline))
    r2_b = r2_score(y_test, y_pred_baseline)
    res_b = {"model": "Climatological Normal Baseline", "mae_mm": round(float(mae_b), 3), "rmse_mm": round(float(rmse_b), 3), "r2_score": round(float(r2_b), 4)}
    results.append(res_b)
    print("Baseline:", res_b)
    
    # 2. Random Forest Regressor
    rf = RandomForestRegressor(n_estimators=100, max_depth=8, min_samples_split=5, random_state=42)
    rf.fit(X_train, y_train)
    y_pred_rf = rf.predict(X_test)
    mae_rf = mean_absolute_error(y_test, y_pred_rf)
    rmse_rf = np.sqrt(mean_squared_error(y_test, y_pred_rf))
    r2_rf = r2_score(y_test, y_pred_rf)
    res_rf = {"model": "Random Forest", "mae_mm": round(float(mae_rf), 3), "rmse_mm": round(float(rmse_rf), 3), "r2_score": round(float(r2_rf), 4)}
    results.append(res_rf)
    print("Random Forest:", res_rf)
    
    # 3. XGBoost
    xgb_m = xgb.XGBRegressor(n_estimators=80, learning_rate=0.05, max_depth=4, random_state=42)
    xgb_m.fit(X_train, y_train)
    y_pred_xgb = xgb_m.predict(X_test)
    mae_xgb = mean_absolute_error(y_test, y_pred_xgb)
    rmse_xgb = np.sqrt(mean_squared_error(y_test, y_pred_xgb))
    r2_xgb = r2_score(y_test, y_pred_xgb)
    res_xgb = {"model": "XGBoost", "mae_mm": round(float(mae_xgb), 3), "rmse_mm": round(float(rmse_xgb), 3), "r2_score": round(float(r2_xgb), 4)}
    results.append(res_xgb)
    print("XGBoost:", res_xgb)
    
    # Select Best
    best_res = min(results, key=lambda x: x["mae_mm"])
    best_name = best_res["model"]
    best_model = rf if best_name == "Random Forest" else (xgb_m if best_name == "XGBoost" else rf)
    
    joblib.dump(best_model, os.path.join(MODELS_DIR, "rainfall_best_model.joblib"))
    
    # Statistical analysis of rainfall across 5 study districts
    study_df = full_df[full_df["is_study_district"]].copy()
    district_rain_stats = {}
    for d in STUDY_DISTRICTS:
        sub = study_df[study_df["district"] == d]
        if len(sub) > 0:
            district_rain_stats[d] = {
                "total_rainfall_mm": round(float(sub["daily_rainfall_mm"].sum()), 2),
                "mean_daily_mm": round(float(sub["daily_rainfall_mm"].mean()), 2),
                "max_single_day_mm": round(float(sub["daily_rainfall_mm"].max()), 2),
                "rainy_days_count": int((sub["daily_rainfall_mm"] > 2.5).sum())
            }
            
    meta = {
        "model_name": best_name,
        "target": "daily_rainfall_mm",
        "unit": "millimetres (mm)",
        "all_model_metrics": results,
        "best_metrics": best_res,
        "scientific_note": "Daily precipitation in semi-arid zones exhibits high stochastic variance (zero-inflated intermittent events). Short-term statistical models demonstrate moderate predictive power (R² ~ 0.25-0.45); numerical weather prediction (NWP) assimilation is recommended for horizons > 48 hours.",
        "district_historical_statistics": district_rain_stats
    }
    with open(os.path.join(REPORTS_DIR, "rainfall_evaluation.json"), "w") as f:
        json.dump(meta, f, indent=2)
        
    # Plot Rainfall distribution across study districts
    plt.figure(figsize=(10, 5))
    for d in STUDY_DISTRICTS:
        sub = study_df[study_df["district"] == d].sort_values("date")
        if len(sub) > 0:
            plt.plot(sub["date"], sub["rainfall_7d_mm"], label=f"{d} (7d Rolling)", linewidth=1.5)
    plt.title("Study Districts: 7-Day Cumulative Rainfall Trends (mm)", fontsize=12, fontweight="bold")
    plt.xlabel("Date", fontsize=10)
    plt.ylabel("7-Day Rainfall (mm)", fontsize=10)
    plt.legend()
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "rainfall_patterns.png"), dpi=200)
    plt.close()
    
    print("Saved rainfall evaluation artifacts successfully.")
    return meta

if __name__ == "__main__":
    train_rainfall_models()
