from typing import Dict, Any
from src.config.config_loader import load_config

class ROIEngine:
    def __init__(self, financial_params: Dict[str, Any] = None):
        config = load_config()
        defaults = config["financials"]
        
        params = financial_params or {}
        self.sample_unit_cost = float(params.get("sample_unit_cost", defaults["default_sample_unit_cost"]))
        self.distribution_cost_unit = float(params.get("distribution_cost_unit", defaults["default_distribution_cost_unit"]))
        self.revenue_per_rx = float(params.get("revenue_per_rx", defaults["default_revenue_per_rx"]))
        self.margin_per_rx = float(params.get("margin_per_rx", defaults["default_margin_per_rx"]))
        self.other_cost = float(params.get("other_cost", defaults["default_other_cost"]))

    def calculate_financials(
        self,
        candidate_quantity: int,
        predicted_future_rx: float,
        baseline_rx: float,
        incremental_rx: float
    ) -> Dict[str, float]:
        q = int(candidate_quantity)
        
        sample_cost = q * self.sample_unit_cost
        dist_cost = q * self.distribution_cost_unit
        total_cost = sample_cost + dist_cost + self.other_cost
        
        incremental_value = incremental_rx * self.revenue_per_rx
        expected_profit = incremental_value - total_cost
        
        expected_roi = (expected_profit / total_cost) if total_cost > 0 else 0.0
        
        return {
            "candidate_quantity": q,
            "sample_cost": round(sample_cost, 2),
            "distribution_cost": round(dist_cost, 2),
            "total_cost": round(total_cost, 2),
            "incremental_value": round(incremental_value, 2),
            "expected_profit": round(expected_profit, 2),
            "expected_roi": round(expected_roi, 4),
            "expected_roi_percentage": round(expected_roi * 100.0, 2)
        }
