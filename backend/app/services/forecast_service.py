"""
AquaPredict Backend Forecast Service
Executes inferences with trained Scikit-learn and XGBoost serialized models.
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
from app.config.settings import settings

class ForecastService:
    def __init__(self):
        self.gw_model = None
        self.gw_meta = None
        self.res_model = None
        self.res_meta = None
        self._load_models()
        
    def _load_models(self):
        gw_path = os.path.join(settings.MODELS_DIR, "groundwater_best_model.joblib")
        gw_meta_path = os.path.join(settings.REPORTS_DIR, "groundwater_evaluation.json")
        if os.path.exists(gw_path) and os.path.exists(gw_meta_path):
            self.gw_model = joblib.load(gw_path)
            with open(gw_meta_path, "r") as f:
                self.gw_meta = json.load(f)
                
        res_path = os.path.join(settings.MODELS_DIR, "reservoir_best_model.joblib")
        res_meta_path = os.path.join(settings.REPORTS_DIR, "reservoir_evaluation.json")
        if os.path.exists(res_path) and os.path.exists(res_meta_path):
            self.res_model = joblib.load(res_path)
            with open(res_meta_path, "r") as f:
                self.res_meta = json.load(f)

    def forecast_groundwater(self, district: str = "Hyderabad", quarters_ahead: int = 4):
        if not self.gw_model or not self.gw_meta:
            self._load_models()
            
        features_path = os.path.join(settings.DATA_DIR, "groundwater_features.csv")
        df_feat = pd.read_csv(features_path)
        d_sub = df_feat[df_feat["district"].str.lower() == district.lower()].sort_values("quarter")
        
        if d_sub.empty:
            d_sub = df_feat.sort_values("quarter")
            district = "Hyderabad"
            
        latest_row = d_sub.iloc[-1]
        feature_names = self.gw_meta["feature_names"]
        rmse = self.gw_meta["best_metrics"]["rmse_mbgl"]
        
        projections = []
        curr_lag1 = float(latest_row["mean_depth_mbgl"])
        curr_lag2 = float(latest_row["lag_1q_depth"]) if pd.notnull(latest_row["lag_1q_depth"]) else curr_lag1
        curr_lag4 = float(latest_row["lag_4q_yoy_depth"]) if pd.notnull(latest_row["lag_4q_yoy_depth"]) else curr_lag1
        
        q_names = ["2024Q1", "2024Q2", "2024Q3", "2024Q4"]
        season_names = ["Winter", "Pre-Monsoon", "Southwest-Monsoon", "Post-Monsoon"]
        typical_rain = [15.0, 85.0, 550.0, 110.0]
        typical_rainy_days = [1, 5, 28, 7]
        
        for step in range(min(quarters_ahead, 4)):
            q_num = (step % 4) + 1
            x_vec = np.zeros(len(feature_names))
            
            # Map core numeric features
            x_vec[0] = curr_lag1 # lag_1q
            x_vec[1] = curr_lag2 # lag_2q
            x_vec[2] = curr_lag4 # lag_4q
            x_vec[3] = (curr_lag1 + curr_lag2) / 2.0 # rolling_mean_4q
            x_vec[4] = q_num
            x_vec[5] = typical_rain[q_num - 1]
            x_vec[6] = typical_rainy_days[q_num - 1]
            
            # Season dummy
            s_col = f"season_{season_names[q_num - 1]}"
            if s_col in feature_names:
                x_vec[feature_names.index(s_col)] = 1.0
                
            # District dummy
            d_col = f"dist_{district}"
            if d_col in feature_names:
                x_vec[feature_names.index(d_col)] = 1.0
                
            pred_depth = float(self.gw_model.predict([x_vec])[0])
            pred_depth = max(1.5, round(pred_depth, 2))
            
            # 95% Confidence Interval (1.96 * RMSE)
            ci_lower = max(0.5, round(pred_depth - 1.96 * rmse, 2))
            ci_upper = round(pred_depth + 1.96 * rmse, 2)
            
            projections.append({
                "target_quarter": q_names[step],
                "season": season_names[q_num - 1],
                "predicted_depth_mbgl": pred_depth,
                "confidence_interval_95": {
                    "lower_bound_mbgl": ci_lower,
                    "upper_bound_mbgl": ci_upper
                },
                "assumed_seasonal_rainfall_mm": typical_rain[q_num - 1]
            })
            
            # Step forward lags
            curr_lag2 = curr_lag1
            curr_lag1 = pred_depth
            
        return {
            "district": district,
            "model_used": self.gw_meta["model_name"],
            "model_rmse_mbgl": rmse,
            "historical_baseline_depth_mbgl": round(float(latest_row["mean_depth_mbgl"]), 2),
            "forecast_horizons": projections
        }

    def forecast_reservoir(self, station: str = "SRI SAILAM PROJECT", days_ahead: int = 30):
        if not self.res_model or not self.res_meta:
            self._load_models()
            
        res_path = os.path.join(settings.DATA_DIR, "reservoir_cleaned.csv")
        df_res = pd.read_csv(res_path)
        sub = df_res[df_res["station"].str.lower() == station.lower()].sort_values("date")
        if sub.empty:
            station = "SRI SAILAM PROJECT"
            sub = df_res[df_res["station"] == station].sort_values("date")
            
        latest_row = sub.iloc[-1]
        gross_cap = float(latest_row["gross_capacity_mcm"]) if pd.notnull(latest_row["gross_capacity_mcm"]) else 6118.0
        feature_names = self.res_meta["feature_names"]
        rmse = self.res_meta["best_metrics"]["rmse_mcm"]
        
        curr_storage = float(latest_row["storage_mcm"])
        curr_lag7 = float(sub.iloc[-7]["storage_mcm"]) if len(sub) >= 7 else curr_storage
        curr_lag30 = float(sub.iloc[-30]["storage_mcm"]) if len(sub) >= 30 else curr_storage
        
        daily_forecasts = []
        sim_storage = curr_storage
        
        for d in range(1, min(days_ahead + 1, 61)):
            x_vec = np.zeros(len(feature_names))
            x_vec[0] = sim_storage
            x_vec[1] = curr_lag7
            x_vec[2] = curr_lag30
            x_vec[3] = sim_storage
            x_vec[4] = sim_storage
            x_vec[5] = 10 # October month
            x_vec[6] = 280 + d
            
            st_col = f"st_{station}"
            if st_col in feature_names:
                x_vec[feature_names.index(st_col)] = 1.0
                
            pred_mcm = float(self.res_model.predict([x_vec])[0])
            pred_mcm = max(0.0, min(gross_cap, round(pred_mcm, 2)))
            pct = round((pred_mcm / gross_cap) * 100.0, 1) if gross_cap > 0 else 0.0
            
            daily_forecasts.append({
                "day": d,
                "predicted_storage_mcm": pred_mcm,
                "storage_percentage": pct
            })
            sim_storage = pred_mcm
            
        return {
            "station": station,
            "gross_capacity_mcm": gross_cap,
            "baseline_storage_mcm": curr_storage,
            "baseline_storage_pct": round((curr_storage / gross_cap) * 100.0, 1) if gross_cap > 0 else 0.0,
            "model_used": self.res_meta["model_name"],
            "model_rmse_mcm": rmse,
            "daily_projections": daily_forecasts
        }

forecast_service = ForecastService()
