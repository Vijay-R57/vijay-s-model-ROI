import json
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any, List
from src.config.config_loader import load_config
from src.utils.metrics import calculate_all_metrics
from src.utils.logger import logger

class OutcomeProcessor:
    def __init__(self, feedback_dir: str = "data/feedback"):
        self.feedback_dir = Path(feedback_dir)
        self.feedback_dir.mkdir(parents=True, exist_ok=True)
        self.config = load_config()
        self.retrain_config = self.config["feedback"]
        
    def process_actual_outcome(
        self,
        allocation_id: str,
        actual_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Processes actual distribution & Rx outcomes for an approved allocation plan.
        Calculates actual ROI and prediction error metrics.
        """
        logger.info(f"Processing execution outcome for allocation plan: {allocation_id}...")
        
        pred_rx = float(actual_data.get("predicted_rx", 0))
        actual_rx = float(actual_data["actual_rx"])
        actual_qty = int(actual_data["actual_quantity"])
        
        unit_cost = float(actual_data.get("sample_unit_cost", self.config["financials"]["default_sample_unit_cost"]))
        dist_cost_unit = float(actual_data.get("distribution_cost_unit", self.config["financials"]["default_distribution_cost_unit"]))
        revenue_per_rx = float(actual_data.get("revenue_per_rx", self.config["financials"]["default_revenue_per_rx"]))
        
        total_cost = actual_qty * (unit_cost + dist_cost_unit)
        actual_revenue = actual_rx * revenue_per_rx
        actual_profit = actual_revenue - total_cost
        actual_roi = (actual_profit / total_cost) if total_cost > 0 else 0.0
        
        abs_error_rx = abs(actual_rx - pred_rx)
        pct_error_rx = (abs_error_rx / actual_rx) if actual_rx > 0 else 0.0
        
        outcome_record = {
            "allocation_id": allocation_id,
            "medicine_id": actual_data.get("medicine_id", ""),
            "hcp_id": actual_data.get("hcp_id", ""),
            "actual_quantity": actual_qty,
            "predicted_rx": pred_rx,
            "actual_rx": actual_rx,
            "abs_error_rx": round(abs_error_rx, 2),
            "pct_error_rx": round(pct_error_rx, 4),
            "predicted_roi": float(actual_data.get("predicted_roi", 0)),
            "actual_cost": round(total_cost, 2),
            "actual_revenue": round(actual_revenue, 2),
            "actual_profit": round(actual_profit, 2),
            "actual_roi": round(actual_roi, 4)
        }
        
        # Save outcome record to feedback directory
        outfile = self.feedback_dir / f"outcome_{allocation_id}.json"
        with open(outfile, "w", encoding="utf-8") as f:
            json.dump(outcome_record, f, indent=2)
            
        logger.info(f"Outcome logged. Actual Rx: {actual_rx} (vs Pred: {pred_rx}), Actual ROI: {actual_roi*100:.2f}%")
        return outcome_record

    def evaluate_retraining_trigger(self) -> Dict[str, Any]:
        """
        Evaluates cumulative prediction errors across outcome records to decide
        whether model retraining should be triggered.
        """
        outcome_files = list(self.feedback_dir.glob("outcome_*.json"))
        if len(outcome_files) < self.retrain_config["min_new_outcomes_for_retrain"]:
            return {
                "should_retrain": False,
                "total_outcomes_evaluated": len(outcome_files),
                "reason": f"Insufficient outcomes logged ({len(outcome_files)}/{self.retrain_config['min_new_outcomes_for_retrain']})"
            }
            
        records = []
        for f in outcome_files:
            with open(f, "r", encoding="utf-8") as file:
                records.append(json.load(file))
                
        df = pd.DataFrame(records)
        metrics = calculate_all_metrics(df["actual_rx"], df["predicted_rx"])
        
        thresh_mape = self.retrain_config["retraining_error_threshold_mape"]
        should_retrain = metrics["mape"] > thresh_mape
        
        return {
            "should_retrain": should_retrain,
            "total_outcomes_evaluated": len(records),
            "mape": round(metrics["mape"], 4),
            "mae": round(metrics["mae"], 2),
            "threshold_mape": thresh_mape,
            "reason": f"MAPE {metrics['mape']:.2f} exceeds threshold {thresh_mape:.2f}" if should_retrain else "Model accuracy within acceptable tolerance."
        }
