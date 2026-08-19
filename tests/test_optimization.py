import pytest
import pandas as pd
from src.optimization.allocation_optimizer import AllocationOptimizer

def test_or_tools_allocation_optimizer():
    # Construct synthetic candidate table for 3 HCPs
    records = [
        {"hcp_id": "H1", "candidate_quantity": 0, "total_cost": 0.0, "incremental_rx": 0.0, "incremental_value": 0.0, "expected_profit": 0.0, "expected_roi": 0.0},
        {"hcp_id": "H1", "candidate_quantity": 50, "total_cost": 150.0, "incremental_rx": 10.0, "incremental_value": 450.0, "expected_profit": 300.0, "expected_roi": 2.0},
        {"hcp_id": "H2", "candidate_quantity": 0, "total_cost": 0.0, "incremental_rx": 0.0, "incremental_value": 0.0, "expected_profit": 0.0, "expected_roi": 0.0},
        {"hcp_id": "H2", "candidate_quantity": 50, "total_cost": 150.0, "incremental_rx": 8.0, "incremental_value": 360.0, "expected_profit": 210.0, "expected_roi": 1.4},
    ]
    cand_df = pd.DataFrame(records)
    
    optimizer = AllocationOptimizer()
    plan, summary = optimizer.solve_allocation(cand_df, max_inventory=100, max_budget=500.0)
    
    assert summary["solver_status"] in ["OPTIMAL", "FEASIBLE"]
    assert summary["total_samples_allocated"] <= 100
    assert summary["total_cost"] <= 500.0
    assert len(plan[plan["candidate_quantity"] > 0]) <= 2
