import os
import json
import pickle
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Any, List, Tuple
import xgboost as xgb
from src.config.config_loader import load_config
from src.utils.metrics import calculate_all_metrics
from src.utils.logger import logger

class RxResponseModel:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or load_config()
        self.model_dir = Path("models/rx_response")
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        self.feature_cols = [
            "samples_given", "current_rx", "patient_volume", "experience_years"
        ]
        self.target_col = "target_future_rx"
        self.model = None
        self.metrics = {}

    def train_and_evaluate(self, train_df: pd.DataFrame) -> Dict[str, Any]:
        if train_df.empty:
            raise ValueError("Training dataframe is empty.")
            
        logger.info(f"Training XGBoost Rx Response Model on {len(train_df)} observed historical records...")
        
        # 80/20 train/test split
        n_train = int(len(train_df) * 0.8)
        train_sub = train_df.iloc[:n_train]
        test_sub = train_df.iloc[n_train:]
        
        X_train, y_train = train_sub[self.feature_cols], train_sub[self.target_col]
        X_test, y_test = test_sub[self.feature_cols], test_sub[self.target_col]
        
        params = dict(self.config["rx_response"]["xgb_params"])
        params["monotone_constraints"] = "(1, 0, 0, 0)" # Enforce monotonic non-decreasing on samples_given
        self.model = xgb.XGBRegressor(**params)
        self.model.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=False)
        
        y_pred = self.model.predict(X_test)
        y_pred = np.maximum(y_pred, 0)
        
        self.metrics = calculate_all_metrics(y_test, y_pred)
        logger.info(f"Rx Response Model Test MAE: {self.metrics['mae']:.2f}, RMSE: {self.metrics['rmse']:.2f}")
        
        self.save_model()
        return self.metrics

    def save_model(self, version: str = "rx_response_xgb_v1"):
        model_path = self.model_dir / f"{version}.pkl"
        with open(model_path, "wb") as f:
            pickle.dump(self.model, f)
            
        meta_path = self.model_dir / f"{version}_metadata.json"
        metadata = {
            "model_version": version,
            "feature_cols": self.feature_cols,
            "target_col": self.target_col,
            "metrics": self.metrics,
            "hyperparameters": self.config["rx_response"]["xgb_params"]
        }
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)
            
        logger.info(f"Saved Rx response model and metadata to {self.model_dir}")

    def load_model(self, version: str = "rx_response_xgb_v1") -> bool:
        model_path = self.model_dir / f"{version}.pkl"
        if not model_path.exists():
            return False
        with open(model_path, "rb") as f:
            self.model = pickle.load(f)
        return True

    def predict_candidate_quantities(
        self,
        hcp_features: Dict[str, Any],
        candidate_quantities: List[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Evaluates candidate sample quantities at inference time to compute predicted Rx,
        baseline Rx (at q=0), incremental Rx, and marginal response.
        """
        if self.model is None:
            if not self.load_model():
                raise RuntimeError("Rx Response model not found.")
                
        quantities = candidate_quantities or self.config["rx_response"]["candidate_quantities"]
        
        # Build evaluation rows for each quantity
        eval_rows = []
        for q in quantities:
            row = {
                "samples_given": q,
                "current_rx": float(hcp_features.get("current_rx", 0)),
                "patient_volume": float(hcp_features.get("patient_volume_monthly", 0)),
                "experience_years": float(hcp_features.get("experience_years", 0))
            }
            eval_rows.append(row)
            
        eval_df = pd.DataFrame(eval_rows)
        preds = self.model.predict(eval_df[self.feature_cols])
        preds = np.maximum(preds, 0)
        preds = np.maximum.accumulate(preds) # Guaranteed monotonic non-decreasing curve
        
        # Baseline Rx (q = 0)
        baseline_rx = float(preds[0])
        
        results = []
        prev_pred = baseline_rx
        for i, q in enumerate(quantities):
            p_rx = float(preds[i])
            inc_rx = max(p_rx - baseline_rx, 0.0)
            marginal_rx = p_rx - prev_pred
            prev_pred = p_rx
            
            results.append({
                "candidate_quantity": q,
                "predicted_future_rx": round(p_rx, 2),
                "baseline_rx": round(baseline_rx, 2),
                "incremental_rx": round(inc_rx, 2),
                "marginal_rx": round(marginal_rx, 2)
            })
            
        return results
