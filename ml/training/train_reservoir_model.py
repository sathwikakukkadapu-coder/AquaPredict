"""
AquaPredict Machine Learning Engine - Reservoir Storage Forecasting
Target: Daily reservoir storage (Million Cubic Metres - MCM).
Uses strict chronological train/test split.
Evaluates Persistence Baseline, Linear Regression, Random Forest, and XGBoost.
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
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

def load_and_prep_reservoir_data():
    df = pd.read_csv(os.path.join(PROCESSED_DIR, "reservoir_cleaned.csv"))
    df["date"] = pd.to_datetime(df["date"])
    
    # Sort chronologically by station and date
    df = df.sort_values(by=["station", "date"]).reset_index(drop=True)
    
    # Generate lag features per station
    df["lag_1d_storage"] = df.groupby("station")["storage_mcm"].shift(1)
    df["lag_7d_storage"] = df.groupby("station")["storage_mcm"].shift(7)
    df["lag_30d_storage"] = df.groupby("station")["storage_mcm"].shift(30)
    df["rolling_mean_7d"] = df.groupby("station")["storage_mcm"].shift(1).rolling(7, min_periods=1).mean()
    df["rolling_mean_30d"] = df.groupby("station")["storage_mcm"].shift(1).rolling(30, min_periods=1).mean()
    
    # Calendar features
    df["month"] = df["date"].dt.month
    df["day_of_year"] = df["date"].dt.dayofyear
    
    # Drop rows without required lags
    df = df.dropna(subset=["lag_1d_storage", "lag_7d_storage", "lag_30d_storage", "storage_mcm"]).copy()
    
    # Station one-hot encoding
    station_dummies = pd.get_dummies(df["station"], prefix="st", drop_first=True)
    
    feature_cols = [
        "lag_1d_storage", "lag_7d_storage", "lag_30d_storage",
        "rolling_mean_7d", "rolling_mean_30d", "month", "day_of_year"
    ]
    
    X = pd.concat([df[feature_cols], station_dummies], axis=1)
    y = df["storage_mcm"]
    
    # Chronological split: <= 2020-12-31 Train, >= 2021-01-01 Test
    split_date = pd.to_datetime("2020-12-31")
    train_mask = df["date"] <= split_date
    test_mask = df["date"] > split_date
    
    X_train, X_test = X[train_mask], X[test_mask]
    y_train, y_test = y[train_mask], y[test_mask]
    
    df_train, df_test = df[train_mask], df[test_mask]
    
    print(f"Reservoir Data Prepared: {len(X)} records across {df['station'].nunique()} reservoirs")
    print(f"Train Set: {len(X_train)} records ({df_train['date'].min().strftime('%Y-%m-%d')} to {df_train['date'].max().strftime('%Y-%m-%d')})")
    print(f"Test Set: {len(X_test)} records ({df_test['date'].min().strftime('%Y-%m-%d')} to {df_test['date'].max().strftime('%Y-%m-%d')})")
    
    return X_train, X_test, y_train, y_test, list(X.columns), df_test

def evaluate_metrics(y_true, y_pred, name="Model"):
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    r2 = r2_score(y_true, y_pred)
    
    # MAPE on non-dry values (> 1.0 MCM)
    valid_mask = y_true > 1.0
    mape = np.mean(np.abs((y_true[valid_mask] - y_pred[valid_mask]) / y_true[valid_mask])) * 100.0 if valid_mask.sum() > 0 else 0.0
    
    return {
        "model": name,
        "mae_mcm": round(float(mae), 3),
        "rmse_mcm": round(float(rmse), 3),
        "r2_score": round(float(r2), 4),
        "mape_percent": round(float(mape), 2)
    }

def train_reservoir_models():
    print("=== Training Reservoir Storage Forecasting Models ===")
    X_train, X_test, y_train, y_test, feature_names, df_test = load_and_prep_reservoir_data()
    
    results = []
    trained_models = {}
    
    # 1. Persistence Baseline
    y_pred_baseline = X_test["lag_1d_storage"].values
    metrics_baseline = evaluate_metrics(y_test.values, y_pred_baseline, name="Persistence Baseline")
    results.append(metrics_baseline)
    print("Baseline:", metrics_baseline)
    
    # 2. Linear Regression
    lr = LinearRegression()
    lr.fit(X_train, y_train)
    y_pred_lr = lr.predict(X_test)
    metrics_lr = evaluate_metrics(y_test.values, y_pred_lr, name="Linear Regression")
    results.append(metrics_lr)
    trained_models["Linear Regression"] = (lr, y_pred_lr)
    print("Linear Regression:", metrics_lr)
    
    # 3. Random Forest (subsampled for fast reproducible training)
    rf = RandomForestRegressor(n_estimators=100, max_depth=12, min_samples_split=6, random_state=42, n_jobs=-1)
    # Fit on sample of 25,000 train rows if larger to ensure fast convergence
    if len(X_train) > 25000:
        sample_idx = np.random.RandomState(42).choice(len(X_train), size=25000, replace=False)
        rf.fit(X_train.iloc[sample_idx], y_train.iloc[sample_idx])
    else:
        rf.fit(X_train, y_train)
    y_pred_rf = rf.predict(X_test)
    metrics_rf = evaluate_metrics(y_test.values, y_pred_rf, name="Random Forest")
    results.append(metrics_rf)
    trained_models["Random Forest"] = (rf, y_pred_rf)
    print("Random Forest:", metrics_rf)
    
    # 4. XGBoost Regressor
    xgb_model = xgb.XGBRegressor(
        n_estimators=120,
        learning_rate=0.05,
        max_depth=6,
        subsample=0.8,
        random_state=42
    )
    if len(X_train) > 25000:
        xgb_model.fit(X_train.iloc[sample_idx], y_train.iloc[sample_idx])
    else:
        xgb_model.fit(X_train, y_train)
    y_pred_xgb = xgb_model.predict(X_test)
    metrics_xgb = evaluate_metrics(y_test.values, y_pred_xgb, name="XGBoost")
    results.append(metrics_xgb)
    trained_models["XGBoost"] = (xgb_model, y_pred_xgb)
    print("XGBoost:", metrics_xgb)
    
    # Select Best Model
    best_result = min(results, key=lambda x: x["rmse_mcm"])
    best_name = best_result["model"]
    print(f"\nBest Model: {best_name} (RMSE: {best_result['rmse_mcm']} MCM, R2: {best_result['r2_score']})")
    
    best_estimator, best_preds = trained_models[best_name] if best_name in trained_models else (rf, y_pred_rf)
    
    # Save Model Artifacts
    joblib.dump(best_estimator, os.path.join(MODELS_DIR, "reservoir_best_model.joblib"))
    
    meta = {
        "model_name": best_name,
        "target": "storage_mcm",
        "unit": "Million Cubic Metres (MCM)",
        "training_period": "2006 to 2020",
        "testing_period": "2021 to 2025",
        "all_model_metrics": results,
        "best_metrics": best_result,
        "feature_names": feature_names
    }
    with open(os.path.join(REPORTS_DIR, "reservoir_evaluation.json"), "w") as f:
        json.dump(meta, f, indent=2)
        
    # Generate Research-Ready Plots
    # 1. Actual vs Predicted
    plt.figure(figsize=(9, 5))
    sample_eval = np.random.RandomState(42).choice(len(y_test), size=min(1500, len(y_test)), replace=False)
    plt.scatter(y_test.values[sample_eval], best_preds[sample_eval], alpha=0.4, color="#059669", edgecolors="none", s=20, label="Test Observations")
    min_v = 0
    max_v = max(y_test.values[sample_eval].max(), best_preds[sample_eval].max())
    plt.plot([min_v, max_v], [min_v, max_v], color="#dc2626", linestyle="--", linewidth=1.5, label="1:1 Fit Line")
    plt.title(f"Reservoir Storage: Actual vs Predicted ({best_name}) - R² = {best_result['r2_score']}", fontsize=12, fontweight="bold")
    plt.xlabel("Actual Storage (MCM)", fontsize=10)
    plt.ylabel("Predicted Storage (MCM)", fontsize=10)
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "reservoir_actual_vs_predicted.png"), dpi=200)
    plt.close()
    
    # 2. Residual Distribution
    resids = y_test.values - best_preds
    plt.figure(figsize=(9, 4))
    plt.hist(resids, bins=40, color="#10b981", edgecolor="white", alpha=0.8, range=(-50, 50))
    plt.axvline(0, color="#dc2626", linestyle="--", linewidth=1.5)
    plt.title(f"Reservoir Storage Residual Distribution ({best_name}) - MAE = {best_result['mae_mcm']} MCM", fontsize=12, fontweight="bold")
    plt.xlabel("Residual (Actual - Predicted, MCM)", fontsize=10)
    plt.ylabel("Frequency", fontsize=10)
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "reservoir_residuals.png"), dpi=200)
    plt.close()
    
    print("Saved reservoir evaluation plots and model successfully.")
    return meta

if __name__ == "__main__":
    train_reservoir_models()
