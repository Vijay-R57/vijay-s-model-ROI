import json
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Any
from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.features.hcp_features import HCPEligibilityEngine, HCPPotentialEngine
from src.models.rx_response_model import RxResponseModel
from src.utils.logger import logger

def run_incremental_rx_validation(project_root: str = "c:/ALONE") -> Dict[str, Any]:
    logger.info("Executing Validation #4 — Incremental Rx Sanity Audit...")
    root = Path(project_root)
    metrics_dir = root / "validation" / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    rx_model = RxResponseModel()
    rx_model.load_model()
    
    med_info = dfs["medicines"].iloc[0].to_dict()
    elig_engine = HCPEligibilityEngine(dfs["hcps"])
    eligible_hcps = elig_engine.get_eligible_hcps(med_info)
    
    inc_rx_list = []
    zero_q_diffs = []
    
    candidate_grid = [0, 10, 25, 50, 100, 150, 200]
    
    for _, hrow in eligible_hcps.head(100).iterrows():
        preds = rx_model.predict_candidate_quantities(hrow.to_dict(), candidate_grid)
        
        # Check q=0 diff vs baseline Rx
        q0_pred = preds[0]["predicted_future_rx"]
        b_rx = preds[0]["baseline_rx"]
        zero_q_diffs.append(abs(q0_pred - b_rx))
        
        for p in preds[1:]: # q > 0
            inc_rx_list.append(p["incremental_rx"])
            
    arr = np.array(inc_rx_list)
    neg_count = int((arr < 0).sum())
    
    inc_metrics = {
        "total_candidate_evaluations": len(inc_rx_list),
        "zero_allocation_diff_max": round(float(np.max(zero_q_diffs)), 4) if zero_q_diffs else 0.0,
        "negative_incremental_rx_count": neg_count,
        "negative_incremental_rx_percentage": round(neg_count / len(arr) * 100.0, 2) if len(arr) > 0 else 0.0,
        "min": round(float(np.min(arr)), 2),
        "max": round(float(np.max(arr)), 2),
        "mean": round(float(np.mean(arr)), 2),
        "median": round(float(np.median(arr)), 2),
        "std": round(float(np.std(arr)), 2),
        "percentiles": {
            "p5": round(float(np.percentile(arr, 5)), 2),
            "p25": round(float(np.percentile(arr, 25)), 2),
            "p50": round(float(np.percentile(arr, 50)), 2),
            "p75": round(float(np.percentile(arr, 75)), 2),
            "p95": round(float(np.percentile(arr, 95)), 2)
        }
    }
    
    with open(metrics_dir / "incremental_rx_metrics.json", "w", encoding="utf-8") as f:
        json.dump(inc_metrics, f, indent=2)
        
    logger.info(f"Incremental Rx Audit Finished: Negative Inc Rx: {neg_count}/{len(arr)}, Mean Inc Rx: {inc_metrics['mean']:.2f}")
    return inc_metrics
