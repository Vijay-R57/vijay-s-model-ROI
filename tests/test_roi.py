import pytest
from src.optimization.roi_engine import ROIEngine

def test_roi_calculation():
    engine = ROIEngine({
        "sample_unit_cost": 2.00,
        "distribution_cost_unit": 1.00,
        "revenue_per_rx": 50.00
    })
    # 50 samples given, 10 incremental Rx
    res = engine.calculate_financials(candidate_quantity=50, predicted_future_rx=25, baseline_rx=15, incremental_rx=10)
    
    assert res["total_cost"] == 150.00 # 50 * 3.00
    assert res["incremental_value"] == 500.00 # 10 * 50.00
    assert res["expected_profit"] == 350.00 # 500 - 150
    assert abs(res["expected_roi"] - (350.0 / 150.0)) < 1e-4
