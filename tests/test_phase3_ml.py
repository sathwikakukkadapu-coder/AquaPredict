"""
AquaPredict Automated Test Suite - Phase 3 Verification
Tests ML model serializations, evaluation reports, plots, and inference validity.
"""

import os
import json
import joblib
import numpy as np
import pytest

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MODELS_DIR = os.path.join(BASE_DIR, "models")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
PLOTS_DIR = os.path.join(REPORTS_DIR, "plots")

def test_models_serialized():
    expected_models = [
        "groundwater_best_model.joblib",
        "reservoir_best_model.joblib",
        "rainfall_best_model.joblib"
    ]
    for m in expected_models:
        path = os.path.join(MODELS_DIR, m)
        assert os.path.exists(path), f"Serialized model missing: {m}"
        assert os.path.getsize(path) > 500, f"Model file unexpectedly small: {m}"

def test_evaluation_reports_and_plots():
    expected_reports = [
        "groundwater_evaluation.json",
        "reservoir_evaluation.json",
        "rainfall_evaluation.json",
        "model_laboratory_metrics.json",
        "MODEL_EVALUATION_REPORT.md"
    ]
    for r in expected_reports:
        path = os.path.join(REPORTS_DIR, r)
        assert os.path.exists(path), f"Report missing: {r}"
        
    expected_plots = [
        "groundwater_actual_vs_predicted.png",
        "groundwater_residuals.png",
        "reservoir_actual_vs_predicted.png",
        "reservoir_residuals.png",
        "rainfall_patterns.png"
    ]
    for p in expected_plots:
        path = os.path.join(PLOTS_DIR, p)
        assert os.path.exists(path), f"Plot missing: {p}"
        assert os.path.getsize(path) > 5000, f"Plot unexpectedly small: {p}"

def test_groundwater_model_inference():
    path = os.path.join(MODELS_DIR, "groundwater_best_model.joblib")
    model = joblib.load(path)
    
    with open(os.path.join(REPORTS_DIR, "groundwater_evaluation.json"), "r") as f:
        meta = json.load(f)
    n_features = len(meta["feature_names"])
    
    # Create sample synthetic input vector matching feature length
    sample = np.zeros((1, n_features))
    sample[0, 0] = 7.5   # lag_1q_depth
    sample[0, 1] = 8.0   # lag_2q_depth
    sample[0, 2] = 7.2   # lag_4q_yoy_depth
    sample[0, 3] = 7.6   # rolling_mean_4q
    sample[0, 4] = 3     # quarter_num (Q3 monsoon)
    sample[0, 5] = 450.0 # quarterly_rainfall_mm
    sample[0, 6] = 25    # rainy_days
    
    pred = model.predict(sample)
    assert len(pred) == 1
    pred_val = float(pred[0])
    # Groundwater table in Telangana usually ranges 1.0 to 30.0 mbgl
    assert 0.0 < pred_val < 40.0, f"Prediction out of realistic hydrological bounds: {pred_val}"

def test_reservoir_model_inference():
    path = os.path.join(MODELS_DIR, "reservoir_best_model.joblib")
    model = joblib.load(path)
    
    with open(os.path.join(REPORTS_DIR, "reservoir_evaluation.json"), "r") as f:
        meta = json.load(f)
    n_features = len(meta["feature_names"])
    
    sample = np.zeros((1, n_features))
    sample[0, 0] = 250.0 # lag_1d_storage
    sample[0, 1] = 248.0 # lag_7d_storage
    sample[0, 2] = 240.0 # lag_30d_storage
    sample[0, 3] = 249.0 # rolling_mean_7d
    sample[0, 4] = 245.0 # rolling_mean_30d
    sample[0, 5] = 8     # month (August)
    sample[0, 6] = 220   # day_of_year
    
    pred = model.predict(sample)
    assert len(pred) == 1
    assert float(pred[0]) >= 0.0, f"Reservoir storage cannot be negative: {pred[0]}"

def test_baseline_comparisons_present():
    with open(os.path.join(REPORTS_DIR, "model_laboratory_metrics.json"), "r") as f:
        metrics = json.load(f)
    gw = metrics["models"]["groundwater_forecasting"]
    assert "Persistence Baseline" in [m["model"] for m in gw["algorithm_comparison"]]
    # Linear Regression beat persistence baseline
    assert gw["best_performance"]["mae_mbgl"] < 1.904
