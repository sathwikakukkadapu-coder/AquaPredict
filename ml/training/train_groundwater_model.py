"""
AquaPredict Machine Learning Engine - Groundwater Forecasting
Target: Quarterly groundwater table depth below ground level (mbgl).
Enforces strict chronological train/test split (no data leakage).
Compares Persistence Baseline, Linear Regression, Random Forest, and XGBoost.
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

STUDY_DISTRICTS = ["Hyderabad", "Rangareddy", "Medchal-Malkajgiri", "Sangareddy", "Siddipet"]

def load_and_prep_data():
    df = pd.read_csv(os.path.join(PROCESSED_DIR, "groundwater_features.csv"))
    
    # Filter valid lag features
    df = df.dropna(subset=["lag_1q_depth", "lag_2q_depth", "mean_depth_mbgl"]).copy()
    
    # Encode categorical features
    season_dummies = pd.get_dummies(df["hydrological_season"], prefix="season", drop_first=True)
    district_dummies = pd.get_dummies(df["district"], prefix="dist", drop_first=True)
    
    feature_cols = [
        "lag_1q_depth", "lag_2q_depth", "lag_4q_yoy_depth", "rolling_mean_4q",
        "quarter_num", "quarterly_rainfall_mm", "rainy_days"
    ]
    
    # Fill YoY lag if NaN with lag_1q (for the first year)
    df["lag_4q_yoy_depth"] = df["lag_4q_yoy_depth"].fillna(df["lag_1q_depth"])
    df["rolling_mean_4q"] = df["rolling_mean_4q"].fillna(df["lag_1q_depth"])
    
    X_num = df[feature_cols].copy()
    X = pd.concat([X_num, season_dummies, district_dummies], axis=1)
    y = df["mean_depth_mbgl"]
    
    # Chronological Split
    # Quarters <= 2018Q4 -> Train (~75%), Quarters >= 2019Q1 -> Test (~25%)
    split_quarter = "2018Q4"
    train_mask = df["quarter"] <= split_quarter
    test_mask = df["quarter"] > split_quarter
    
    X_train, X_test = X[train_mask], X[test_mask]
    y_train, y_test = y[train_mask], y[test_mask]
    
    df_train, df_test = df[train_mask], df[test_mask]
    
    print(f"Data Prepared: {len(X)} records across {df['district'].nunique()} districts")
    print(f"Train Set: {len(X_train)} records ({df_train['quarter'].min()} to {df_train['quarter'].max()})")
    print(f"Test Set: {len(X_test)} records ({df_test['quarter'].min()} to {df_test['quarter'].max()})")
    
    return X_train, X_test, y_train, y_test, list(X.columns), df_test

def evaluate_predictions(y_true, y_pred, name="Model"):
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    r2 = r2_score(y_true, y_pred)
    
    # Numerically meaningful MAPE (avoid division by near zero)
    valid_mask = np.abs(y_true) > 0.5
    mape = np.mean(np.abs((y_true[valid_mask] - y_pred[valid_mask]) / y_true[valid_mask])) * 100.0
    
    metrics = {
        "model": name,
        "mae_mbgl": round(float(mae), 3),
        "rmse_mbgl": round(float(rmse), 3),
        "r2_score": round(float(r2), 4),
        "mape_percent": round(float(mape), 2)
    }
    return metrics

def train_groundwater_models():
    print("=== Training Groundwater Forecasting Models ===")
    X_train, X_test, y_train, y_test, feature_names, df_test = load_and_prep_data()
    
    results = []
    trained_models = {}
    
    # 1. Baseline: Persistence Model (y_hat = lag_1q)
    y_pred_baseline = X_test["lag_1q_depth"].values
    metrics_baseline = evaluate_predictions(y_test.values, y_pred_baseline, name="Persistence Baseline")
    results.append(metrics_baseline)
    print("Baseline:", metrics_baseline)
    
    # 2. Linear Regression
    lr = LinearRegression()
    lr.fit(X_train, y_train)
    y_pred_lr = lr.predict(X_test)
    metrics_lr = evaluate_predictions(y_test.values, y_pred_lr, name="Linear Regression")
    results.append(metrics_lr)
    trained_models["Linear Regression"] = (lr, y_pred_lr)
    print("Linear Regression:", metrics_lr)
    
    # 3. Random Forest Regressor
    rf = RandomForestRegressor(n_estimators=150, max_depth=10, min_samples_split=4, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    y_pred_rf = rf.predict(X_test)
    metrics_rf = evaluate_predictions(y_test.values, y_pred_rf, name="Random Forest")
    results.append(metrics_rf)
    trained_models["Random Forest"] = (rf, y_pred_rf)
    print("Random Forest:", metrics_rf)
    
    # 4. XGBoost Regressor
    xgb_model = xgb.XGBRegressor(
        n_estimators=150,
        learning_rate=0.04,
        max_depth=5,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42
    )
    xgb_model.fit(X_train, y_train)
    y_pred_xgb = xgb_model.predict(X_test)
    metrics_xgb = evaluate_predictions(y_test.values, y_pred_xgb, name="XGBoost")
    results.append(metrics_xgb)
    trained_models["XGBoost"] = (xgb_model, y_pred_xgb)
    print("XGBoost:", metrics_xgb)
    
    # Select Best Model based on RMSE
    best_result = min(results, key=lambda x: x["rmse_mbgl"])
    best_name = best_result["model"]
    print(f"\nBest Model: {best_name} (RMSE: {best_result['rmse_mbgl']} mbgl, R2: {best_result['r2_score']})")
    
    # Feature Importances for Tree Models
    rf_importances = dict(zip(feature_names[:10], [round(float(v), 4) for v in rf.feature_importances_[:10]]))
    
    # Save Best Model and Metadata
    best_estimator, best_preds = trained_models[best_name] if best_name in trained_models else (rf, y_pred_rf)
    
    model_path = os.path.join(MODELS_DIR, "groundwater_best_model.joblib")
    joblib.dump(best_estimator, model_path)
    
    meta = {
        "model_name": best_name,
        "target": "mean_depth_mbgl",
        "unit": "metres below ground level",
        "training_period": "2007Q2 to 2018Q4",
        "testing_period": "2019Q1 to 2023Q3",
        "all_model_metrics": results,
        "best_metrics": best_result,
        "feature_names": feature_names,
        "top_features": rf_importances
    }
    with open(os.path.join(REPORTS_DIR, "groundwater_evaluation.json"), "w") as f:
        json.dump(meta, f, indent=2)
        
    # Generate Research-Ready Plots
    # 1. Actual vs Predicted
    plt.figure(figsize=(9, 5))
    plt.scatter(y_test, best_preds, alpha=0.5, color="#1e40af", edgecolors="none", s=25, label="Test Observations")
    min_val = min(y_test.min(), best_preds.min())
    max_val = max(y_test.max(), best_preds.max())
    plt.plot([min_val, max_val], [min_val, max_val], color="#dc2626", linestyle="--", linewidth=1.5, label="1:1 Perfect Fit")
    plt.title(f"Groundwater Depth: Actual vs Predicted ({best_name}) - R² = {best_result['r2_score']}", fontsize=12, fontweight="bold")
    plt.xlabel("Actual Depth (mbgl)", fontsize=10)
    plt.ylabel("Predicted Depth (mbgl)", fontsize=10)
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.legend(frameon=True)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "groundwater_actual_vs_predicted.png"), dpi=200)
    plt.close()
    
    # 2. Residual Distribution Plot
    residuals = y_test - best_preds
    plt.figure(figsize=(9, 4))
    plt.hist(residuals, bins=30, color="#0284c7", edgecolor="white", alpha=0.8)
    plt.axvline(0, color="#dc2626", linestyle="--", linewidth=1.5)
    plt.title(f"Groundwater Depth Residual Distribution ({best_name}) - MAE = {best_result['mae_mbgl']} m", fontsize=12, fontweight="bold")
    plt.xlabel("Residual (Actual - Predicted, m)", fontsize=10)
    plt.ylabel("Frequency", fontsize=10)
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "groundwater_residuals.png"), dpi=200)
    plt.close()
    
    print("Saved plots and model artifacts successfully.")
    return meta

if __name__ == "__main__":
    train_groundwater_models()
