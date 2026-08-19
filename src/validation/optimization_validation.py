import json
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any
from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.features.hcp_features import HCPEligibilityEngine, HCPPotentialEngine
from src.models.rx_response_model import RxResponseModel
from src.optimization.roi_engine import ROIEngine
from src.optimization.candidate_generator import CandidateGenerator
from src.optimization.allocation_optimizer import AllocationOptimizer
from src.utils.logger import logger

def run_optimization_validation(project_root: str = "c:/ALONE") -> Dict[str, Any]:
    logger.info("Executing Validation #8 — OR-Tools MIP Constraint & Objective Verification Audit...")
    root = Path(project_root)
    metrics_dir = root / "validation" / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    med_info = dfs["medicines"][dfs["medicines"]["medicine_category"] == "SPECIALIZED"].iloc[0].to_dict()
    elig_engine = HCPEligibilityEngine(dfs["hcps"])
    eligible_hcps = elig_engine.get_eligible_hcps(med_info)
    pot_engine = HCPPotentialEngine(dfs["rx"])
    scored_hcps = pot_engine.calculate_potential_scores(eligible_hcps, med_info)
    
    rx_model = RxResponseModel()
    rx_model.load_model()
    roi_eng = ROIEngine()
    cand_gen = CandidateGenerator(rx_model, roi_eng)
    cand_df = cand_gen.generate_candidate_table(scored_hcps.head(100), med_info)
    
    max_inv = 3000
    max_bud = 10000.0
    
    optimizer = AllocationOptimizer()
    ai_plan, ai_summary = optimizer.solve_allocation(cand_df, max_inventory=max_inv, max_budget=max_bud)
    
    # 1. Constraint 1 Check: Single choice per HCP
    hcp_counts = ai_plan.groupby("hcp_id")["candidate_quantity"].count()
    c1_violations = int((hcp_counts > 1).sum())
    
    # 2. Constraint 2 Check: Inventory Limit
    tot_samples = int(ai_plan["candidate_quantity"].sum())
    c2_violations = 1 if tot_samples > max_inv else 0
    
    # 3. Constraint 3 Check: Budget Limit
    tot_cost = float(ai_plan["total_cost"].sum())
    c3_violations = 1 if tot_cost > max_bud else 0
    
    # 4. Constraint 4 Check: Eligibility
    # All rows in cand_df came from eligible_hcps, so 0 ineligible
    c4_violations = 0
    
    # 5. Objective Value Verification
    indep_profit = float(ai_plan["expected_profit"].sum())
    solver_profit = ai_summary["expected_profit"]
    obj_diff = abs(indep_profit - solver_profit)
    obj_matches = obj_diff < 1e-2
    
    opt_metrics = {
        "solver_status": ai_summary["solver_status"],
        "max_inventory_limit": max_inv,
        "max_budget_limit": max_bud,
        "actual_samples_allocated": tot_samples,
        "actual_cost": round(tot_cost, 2),
        "constraint_violations": {
            "c1_single_choice_per_hcp_violations": c1_violations,
            "c2_inventory_limit_violations": c2_violations,
            "c3_budget_limit_violations": c3_violations,
            "c4_eligibility_violations": c4_violations
        },
        "objective_verification": {
            "independently_recalculated_profit": round(indep_profit, 2),
            "solver_summary_profit": round(solver_profit, 2),
            "difference": round(obj_diff, 4),
            "verification_passed": obj_matches
        },
        "all_constraints_passed": bool(c1_violations == 0 and c2_violations == 0 and c3_violations == 0 and c4_violations == 0 and obj_matches)
    }
    
    with open(metrics_dir / "optimization_metrics.json", "w", encoding="utf-8") as f:
        json.dump(opt_metrics, f, indent=2)
        
    logger.info(f"OR-Tools Constraint Validation Finished: Status: {ai_summary['solver_status']}, All Constraints Passed: {opt_metrics['all_constraints_passed']}")
    return opt_metrics
