import pandas as pd
from typing import Dict, Any
from src.optimization.candidate_generator import CandidateGenerator
from src.optimization.allocation_optimizer import AllocationOptimizer
from src.utils.logger import logger

class WhatIfEngine:
    def __init__(
        self,
        candidate_generator: CandidateGenerator,
        optimizer: AllocationOptimizer
    ):
        self.candidate_generator = candidate_generator
        self.optimizer = optimizer

    def run_scenario(
        self,
        eligible_hcps_df: pd.DataFrame,
        medicine_info: Dict[str, Any],
        scenario_params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Executes a non-mutating what-if scenario simulation.
        Reuses the exact decision pipeline.
        """
        logger.info(f"Running What-If Scenario with parameters: {scenario_params}...")
        
        # Filter HCPs if location constraint in scenario
        scen_hcps = eligible_hcps_df.copy()
        if scenario_params.get("location_id"):
            scen_hcps = scen_hcps[scen_hcps["location_id"] == scenario_params["location_id"]]
            
        candidate_quantities = scenario_params.get("candidate_quantities")
        
        # Generate candidates
        cand_df = self.candidate_generator.generate_candidate_table(
            scen_hcps,
            medicine_info,
            candidate_quantities=candidate_quantities
        )
        
        # Solve scenario allocation
        scen_plan, scen_summary = self.optimizer.solve_allocation(
            cand_df,
            max_inventory=scenario_params.get("max_inventory"),
            max_budget=scenario_params.get("max_budget"),
            objective=scenario_params.get("objective")
        )
        
        # Baseline comparison within scenario
        base_plan, base_summary = self.optimizer.calculate_baseline_allocation(
            cand_df,
            max_inventory=scenario_params.get("max_inventory") or self.optimizer.opt_config["max_total_inventory"]
        )
        
        delta = self.optimizer.compare_ai_vs_baseline(scen_summary, base_summary)
        
        return {
            "scenario_params": scenario_params,
            "scenario_summary": scen_summary,
            "baseline_summary": base_summary,
            "delta_analysis": delta,
            "top_allocated_hcps": scen_plan[scen_plan["candidate_quantity"] > 0][["hcp_id", "hcp_name", "candidate_quantity", "incremental_rx", "expected_profit", "expected_roi"]].head(10).to_dict(orient="records")
        }
