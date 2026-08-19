import json
import sqlite3
import pandas as pd
from pathlib import Path
from typing import Dict, Any
from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.features.hcp_features import HCPEligibilityEngine, HCPPotentialEngine
from src.models.rx_response_model import RxResponseModel
from src.optimization.roi_engine import ROIEngine
from src.optimization.candidate_generator import CandidateGenerator
from src.optimization.allocation_optimizer import AllocationOptimizer
from src.scenarios.what_if_engine import WhatIfEngine
from src.utils.logger import logger

def run_what_if_validation(project_root: str = "c:/ALONE") -> Dict[str, Any]:
    logger.info("Executing Validation #10 — What-If Consistency & Database Non-Mutation Audit...")
    root = Path(project_root)
    metrics_dir = root / "validation" / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    
    db_path = root / "data" / "interim" / "antigravity_pharmaceutical.db"
    
    # 1. DB Non-Mutation Audit (Test D)
    def get_db_row_counts():
        if not db_path.exists():
            return {}
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        tables = ["locations", "hospitals", "hcps", "medicines", "historical_rx", "historical_sales", "sample_distribution_history"]
        counts = {}
        for t in tables:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {t}")
                counts[t] = cursor.fetchone()[0]
            except Exception:
                counts[t] = 0
        conn.close()
        return counts
        
    counts_before = get_db_row_counts()
    
    # Setup engines
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    rx_model = RxResponseModel()
    rx_model.load_model()
    roi_eng = ROIEngine()
    cand_gen = CandidateGenerator(rx_model, roi_eng)
    optimizer = AllocationOptimizer()
    what_if = WhatIfEngine(cand_gen, optimizer)
    
    med_info = dfs["medicines"].iloc[0].to_dict()
    elig_engine = HCPEligibilityEngine(dfs["hcps"])
    eligible = elig_engine.get_eligible_hcps(med_info)
    pot_engine = HCPPotentialEngine(dfs["rx"])
    scored_hcps = pot_engine.calculate_potential_scores(eligible.head(100), med_info)
    
    # Test A: Identical Inputs
    res_base = what_if.run_scenario(scored_hcps, med_info, {"max_inventory": 5000, "max_budget": 20000.0})
    res_test_a = what_if.run_scenario(scored_hcps, med_info, {"max_inventory": 5000, "max_budget": 20000.0})
    
    diff_a = abs(res_base["scenario_summary"]["expected_profit"] - res_test_a["scenario_summary"]["expected_profit"])
    test_a_passed = bool(diff_a < 1e-3)
    
    # Test B: Increased Inventory
    res_test_b = what_if.run_scenario(scored_hcps, med_info, {"max_inventory": 8000, "max_budget": 20000.0})
    test_b_passed = bool(res_test_b["scenario_summary"]["expected_profit"] >= res_base["scenario_summary"]["expected_profit"] - 1e-3)
    
    # Test C: Reduced Budget
    res_test_c = what_if.run_scenario(scored_hcps, med_info, {"max_inventory": 5000, "max_budget": 5000.0})
    test_c_passed = bool(res_test_c["scenario_summary"]["total_cost"] <= 5000.0 + 1e-3)
    
    # Re-check DB row counts after What-If
    counts_after = get_db_row_counts()
    db_mutated = counts_before != counts_after
    test_d_passed = not db_mutated
    
    what_if_metrics = {
        "test_a_identical_inputs_consistency": {"passed": test_a_passed, "difference": round(diff_a, 4)},
        "test_b_increased_inventory_profit_growth": {"passed": test_b_passed, "base_profit": res_base["scenario_summary"]["expected_profit"], "increased_profit": res_test_b["scenario_summary"]["expected_profit"]},
        "test_c_reduced_budget_constraint": {"passed": test_c_passed, "actual_cost": res_test_c["scenario_summary"]["total_cost"], "budget_limit": 5000.0},
        "test_d_database_non_mutation": {"passed": test_d_passed, "db_row_counts_before": counts_before, "db_row_counts_after": counts_after},
        "all_tests_passed": bool(test_a_passed and test_b_passed and test_c_passed and test_d_passed)
    }
    
    with open(metrics_dir / "what_if_metrics.json", "w", encoding="utf-8") as f:
        json.dump(what_if_metrics, f, indent=2)
        
    logger.info(f"What-If Validation Finished: Non-Mutation Test D: {test_d_passed}, All Tests Passed: {what_if_metrics['all_tests_passed']}")
    return what_if_metrics
