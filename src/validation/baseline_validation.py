import json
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
from src.utils.logger import logger

def run_baseline_validation(project_root: str = "c:/ALONE") -> Dict[str, Any]:
    logger.info("Executing Validation #9 — Multi-Scenario AI vs Baseline Comparison Recalculation Audit...")
    root = Path(project_root)
    metrics_dir = root / "validation" / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    rx_model = RxResponseModel()
    rx_model.load_model()
    roi_eng = ROIEngine()
    cand_gen = CandidateGenerator(rx_model, roi_eng)
    optimizer = AllocationOptimizer()
    
    med_info = dfs["medicines"].iloc[0].to_dict()
    elig_engine = HCPEligibilityEngine(dfs["hcps"])
    eligible_hcps = elig_engine.get_eligible_hcps(med_info)
    pot_engine = HCPPotentialEngine(dfs["rx"])
    scored_hcps = pot_engine.calculate_potential_scores(eligible_hcps, med_info)
    
    cand_df = cand_gen.generate_candidate_table(scored_hcps.head(300), med_info)
    
    scenarios = [
        {"name": "Low Resource Scenario", "max_inventory": 2500, "max_budget": 10000.0},
        {"name": "Medium Resource Scenario", "max_inventory": 5000, "max_budget": 20000.0},
        {"name": "High Resource Scenario", "max_inventory": 10000, "max_budget": 40000.0}
    ]
    
    scenario_results = []
    ai_wins_count = 0
    
    for s in scenarios:
        ai_plan, ai_sum = optimizer.solve_allocation(cand_df, max_inventory=s["max_inventory"], max_budget=s["max_budget"])
        base_plan, base_sum = optimizer.calculate_baseline_allocation(cand_df, max_inventory=s["max_inventory"])
        delta = optimizer.compare_ai_vs_baseline(ai_sum, base_sum)
        
        if delta["profit_improvement"] > 0:
            ai_wins_count += 1
            
        scenario_results.append({
            "scenario": s["name"],
            "max_inventory": s["max_inventory"],
            "max_budget": s["max_budget"],
            "ai_summary": ai_sum,
            "baseline_summary": base_sum,
            "delta_comparison": delta
        })
        
    baseline_metrics = {
        "discovered_baseline_strategy": "Fixed sample allocation (50 samples) to top potential HCPs until inventory exhausted",
        "total_scenarios_evaluated": len(scenarios),
        "ai_outperforms_baseline_scenarios_count": ai_wins_count,
        "scenarios": scenario_results
    }
    
    with open(metrics_dir / "baseline_comparison.json", "w", encoding="utf-8") as f:
        json.dump(baseline_metrics, f, indent=2)
        
    logger.info(f"Baseline Validation Finished: AI Outperforms Baseline in {ai_wins_count}/{len(scenarios)} scenarios.")
    return baseline_metrics
