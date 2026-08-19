import os
import json
import pickle
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Any, Tuple
import xgboost as xgb
from src.config.config_loader import load_config
from src.utils.metrics import calculate_all_metrics
from src.utils.logger import logger

class DemandForecaster:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or load_config()
        self.model_dir = Path("models/demand_forecast")
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        self.feature_cols = [
            "sales_lag_1", "sales_lag_2", "sales_lag_3",
            "sales_ma_3", "sales_ma_6", "growth_1m", "growth_3m",
            "trend", "month", "quarter"
        ]
        self.target_col = "target_units_sold"
        self.model = None
        self.metrics = {}

    def split_data_chronologically(self, feature_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        periods = sorted(feature_df["period"].unique())
        n_periods = len(periods)
        
        train_cutoff_idx = int(n_periods * self.config["forecasting"]["train_ratio"])
        val_cutoff_idx = train_cutoff_idx + int(n_periods * self.config["forecasting"]["val_ratio"])
        
        train_periods = periods[:train_cutoff_idx]
        val_periods = periods[train_cutoff_idx:val_cutoff_idx]
        test_periods = periods[val_cutoff_idx:]
        
        train_df = feature_df[feature_df["period"].isin(train_periods)].copy()
        val_df = feature_df[feature_df["period"].isin(val_periods)].copy()
        test_df = feature_df[feature_df["period"].isin(test_periods)].copy()
        
        logger.info(f"Chronological split: Train ({len(train_periods)} periods, {len(train_df)} rows), Val ({len(val_periods)} periods, {len(val_df)} rows), Test ({len(test_periods)} periods, {len(test_df)} rows)")
        return train_df, val_df, test_df

    def train_and_evaluate(self, feature_df: pd.DataFrame) -> Dict[str, Any]:
        train_df, val_df, test_df = self.split_data_chronologically(feature_df)
        
        X_train, y_train = train_df[self.feature_cols], train_df[self.target_col]
        X_val, y_val = val_df[self.feature_cols], val_df[self.target_col]
        X_test, y_test = test_df[self.feature_cols], test_df[self.target_col]
        
        params = self.config["forecasting"]["xgb_params"]
        logger.info(f"Training XGBoost Demand Forecaster with params: {params}...")
        
        self.model = xgb.XGBRegressor(**params)
        self.model.fit(
            X_train, y_train,
            eval_set=[(X_val, y_val)],
            verbose=False
        )
        
        # Test predictions
        y_pred = self.model.predict(X_test)
        y_pred = np.maximum(y_pred, 0) # Non-negative sales
        
        # Evaluated Metrics vs Baselines
        model_metrics = calculate_all_metrics(y_test, y_pred)
        
        # Baseline 1: Last-Period Demand (sales_lag_1)
        b1_pred = test_df["sales_lag_1"].values
        b1_metrics = calculate_all_metrics(y_test, b1_pred)
        
        # Baseline 2: Moving-Average Demand (sales_ma_3)
        b2_pred = test_df["sales_ma_3"].values
        b2_metrics = calculate_all_metrics(y_test, b2_pred)
        
        self.metrics = {
            "model": model_metrics,
            "baseline_last_period": b1_metrics,
            "baseline_moving_avg": b2_metrics,
            "outperforms_last_period_mae": model_metrics["mae"] < b1_metrics["mae"],
            "outperforms_moving_avg_mae": model_metrics["mae"] < b2_metrics["mae"]
        }
        
        logger.info(f"XGBoost Test MAE: {model_metrics['mae']:.2f} (vs LastPeriod: {b1_metrics['mae']:.2f}, MovingAvg: {b2_metrics['mae']:.2f})")
        logger.info(f"XGBoost Test RMSE: {model_metrics['rmse']:.2f}")
        
        # Save Model Artifacts
        self.save_model()
        return self.metrics

    def save_model(self, version: str = "demand_xgb_v1"):
        model_path = self.model_dir / f"{version}.pkl"
        with open(model_path, "wb") as f:
            pickle.dump(self.model, f)
            
        meta_path = self.model_dir / f"{version}_metadata.json"
        metadata = {
            "model_version": version,
            "feature_cols": self.feature_cols,
            "target_col": self.target_col,
            "metrics": self.metrics,
            "hyperparameters": self.config["forecasting"]["xgb_params"]
        }
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)
            
        logger.info(f"Saved demand forecasting model and metadata to {self.model_dir}")

    def load_model(self, version: str = "demand_xgb_v1") -> bool:
        model_path = self.model_dir / f"{version}.pkl"
        if not model_path.exists():
            return False
        with open(model_path, "rb") as f:
            self.model = pickle.load(f)
        return True

    def predict(self, feature_rows: pd.DataFrame) -> np.ndarray:
        if self.model is None:
            if not self.load_model():
                raise RuntimeError("Demand forecasting model not found.")
        X = feature_rows[self.feature_cols]
        preds = self.model.predict(X)
        return np.maximum(preds, 0)
