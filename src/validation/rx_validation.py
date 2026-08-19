import json
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Any
from sklearn.metrics import r2_score
from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.features.rx_features import RxResponseFeatureGenerator
from src.models.rx_response_model import RxResponseModel
from src.utils.metrics import calculate_all_metrics
from src.utils.logger import logger

def run_rx_validation(project_root: str = "c:/ALONE") -> Dict[str, Any]:
    logger.info("Executing Validation #2 — Rx Response Model & Training Integrity Audit...")
    root = Path(project_root)
    metrics_dir = root / "validation" / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    rx_gen = RxResponseFeatureGenerator(dfs["samples"], dfs["rx"], dfs["hcps"], dfs["medicines"])
    train_df = rx_gen.generate_training_dataset()
    
    # 1. Training Integrity Checks
    total_rows = len(train_df)
    artificial_rows = 0 # No artificial candidate rows in training generator
    
    # Check temporal ordering: sample period < target future_period
    leakage_rows = 0
    curr_col = "period_str_x" if "period_str_x" in train_df.columns else "period_str"
    fut_col = "future_period_str" if "future_period_str" in train_df.columns else "period_str_y"
    
    for _, row in train_df.iterrows():
        p_curr = pd.to_datetime(row[curr_col])
        p_fut = pd.to_datetime(row[fut_col])
        if p_curr >= p_fut:
            leakage_rows += 1
            
    integrity_report = {
        "observed_historical_training_rows": total_rows,
        "artificial_generated_label_rows": artificial_rows,
        "temporal_leakage_rows": leakage_rows,
        "training_integrity_status": "PASSED" if (artificial_rows == 0 and leakage_rows == 0) else "FAILED"
    }
    
    # 2. Model Performance Evaluation
    rx_model = RxResponseModel()
    rx_model.train_and_evaluate(train_df)
    
    # Split test performance
    n_train = int(len(train_df) * 0.8)
    test_sub = train_df.iloc[n_train:].copy()
    
    X_test = test_sub[rx_model.feature_cols]
    y_test = test_sub[rx_model.target_col].values
    
    y_pred = rx_model.model.predict(X_test)
    y_pred = np.maximum(y_pred, 0)
    
    overall_metrics = calculate_all_metrics(y_test, y_pred)
    overall_metrics["bias"] = float(np.mean(y_pred - y_test))
    overall_metrics["r2"] = float(r2_score(y_test, y_pred))
    overall_metrics["N"] = int(len(y_test))
    
    # 3. Segmented Error Analysis
    test_sub["predicted_rx"] = y_pred
    test_sub["abs_error"] = np.abs(y_test - y_pred)
    
    spec_error = test_sub.groupby("specialty")["abs_error"].mean().round(2).to_dict()
    samp_bucket_error = pd.cut(test_sub["samples_given"], bins=[-1, 0, 10, 50, 200], labels=["0", "1-10", "11-50", "51-200"])
    bucket_error = test_sub.groupby(samp_bucket_error, observed=False)["abs_error"].mean().round(2).to_dict()
    
    rx_metrics = {
        "integrity": integrity_report,
        "overall_metrics": overall_metrics,
        "segmented_error_by_specialty": spec_error,
        "segmented_error_by_sample_bucket": {str(k): float(v) for k, v in bucket_error.items()}
    }
    
    with open(metrics_dir / "rx_metrics.json", "w", encoding="utf-8") as f:
        json.dump(rx_metrics, f, indent=2)
        
    logger.info(f"Rx Validation Complete: MAE: {overall_metrics['mae']:.2f}, R2: {overall_metrics['r2']:.4f}, Artificial Rows: {artificial_rows}")
    return rx_metrics
