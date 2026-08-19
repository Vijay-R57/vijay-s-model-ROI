import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple
from ortools.linear_solver import pywraplp
from src.config.config_loader import load_config
from src.utils.logger import logger

class AllocationOptimizer:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or load_config()
        self.opt_config = self.config["optimization"]
        
    def solve_allocation(
        self,
        candidate_df: pd.DataFrame,
        max_inventory: int = None,
        max_budget: float = None,
        objective: str = None
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Solves MIP sample allocation optimization using Google OR-Tools.
        """
        inv_limit = max_inventory if max_inventory is not None else self.opt_config["max_total_inventory"]
        budget_limit = max_budget if max_budget is not None else self.opt_config["max_total_budget"]
        obj_type = objective or self.opt_config["primary_objective"]
        
        logger.info(f"Solving OR-Tools Allocation MIP (Inventory Limit: {inv_limit}, Budget Limit: ${budget_limit:,.2f}, Objective: {obj_type})...")
        
        # Create SCIP solver (or CBC fallback)
        solver = pywraplp.Solver.CreateSolver("SCIP")
        if not solver:
            solver = pywraplp.Solver.CreateSolver("CBC")
        if not solver:
            raise RuntimeError("Neither SCIP nor CBC solver could be created in OR-Tools.")
            
        solver.set_time_limit(int(self.opt_config["solver_timeout_seconds"] * 1000))
        
        # Decision Variables x_i in {0, 1}
        x = {}
        for idx, row in candidate_df.iterrows():
            x[idx] = solver.BoolVar(f"x_{idx}")
            
        # 1. Exactly one quantity per HCP constraint
        hcp_groups = candidate_df.groupby("hcp_id").groups
        for hcp_id, indices in hcp_groups.items():
            solver.Add(solver.Sum([x[i] for i in indices]) <= 1)
            
        # 2. Inventory Constraint
        inventory_expr = solver.Sum([int(candidate_df.loc[i, "candidate_quantity"]) * x[i] for i in candidate_df.index])
        solver.Add(inventory_expr <= inv_limit)
        
        # 3. Budget Constraint
        budget_expr = solver.Sum([float(candidate_df.loc[i, "total_cost"]) * x[i] for i in candidate_df.index])
        solver.Add(budget_expr <= budget_limit)
        
        # Set Objective
        if obj_type == "maximize_incremental_rx":
            obj_expr = solver.Sum([float(candidate_df.loc[i, "incremental_rx"]) * x[i] for i in candidate_df.index])
        elif obj_type == "maximize_expected_value":
            obj_expr = solver.Sum([float(candidate_df.loc[i, "incremental_value"]) * x[i] for i in candidate_df.index])
        elif obj_type == "maximize_roi":
            obj_expr = solver.Sum([float(candidate_df.loc[i, "expected_roi"]) * x[i] for i in candidate_df.index])
        else: # maximize_expected_profit (default)
            obj_expr = solver.Sum([float(candidate_df.loc[i, "expected_profit"]) * x[i] for i in candidate_df.index])
            
        solver.Maximize(obj_expr)
        
        status = solver.Solve()
        
        selected_indices = []
        if status in [pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE]:
            for idx in candidate_df.index:
                if x[idx].solution_value() > 0.5:
                    selected_indices.append(idx)
        else:
            logger.error("OR-Tools Solver failed to find a feasible solution.")
            
        ai_plan = candidate_df.loc[selected_indices].copy()
        
        summary = {
            "solver_status": "OPTIMAL" if status == pywraplp.Solver.OPTIMAL else "FEASIBLE",
            "total_allocated_hcps": int(len(ai_plan[ai_plan["candidate_quantity"] > 0])),
            "total_samples_allocated": int(ai_plan["candidate_quantity"].sum()),
            "inventory_limit": inv_limit,
            "inventory_utilization_pct": round(float(ai_plan["candidate_quantity"].sum()) / inv_limit * 100.0, 2) if inv_limit > 0 else 0.0,
            "total_cost": round(float(ai_plan["total_cost"].sum()), 2),
            "budget_limit": budget_limit,
            "budget_utilization_pct": round(float(ai_plan["total_cost"].sum()) / budget_limit * 100.0, 2) if budget_limit > 0 else 0.0,
            "predicted_incremental_rx": round(float(ai_plan["incremental_rx"].sum()), 2),
            "predicted_incremental_value": round(float(ai_plan["incremental_value"].sum()), 2),
            "expected_profit": round(float(ai_plan["expected_profit"].sum()), 2),
            "expected_roi": round(float(ai_plan["expected_profit"].sum()) / float(ai_plan["total_cost"].sum()), 4) if ai_plan["total_cost"].sum() > 0 else 0.0
        }
        
        logger.info(f"Optimization finished: Allocated {summary['total_samples_allocated']} samples across {summary['total_allocated_hcps']} HCPs. Expected Profit: ${summary['expected_profit']:,.2f}, ROI: {summary['expected_roi']*100:.2f}%")
        return ai_plan, summary

    def calculate_baseline_allocation(
        self,
        candidate_df: pd.DataFrame,
        max_inventory: int,
        fixed_quantity: int = 50
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Baseline allocation strategy: allocates fixed samples to HCPs top-ranked by potential score.
        """
        # Get unique HCPs with potential scores
        unique_hcps = candidate_df.drop_duplicates(subset=["hcp_id"]).sort_values("hcp_potential_score", ascending=False).copy()
        
        selected_rows = []
        rem_inv = max_inventory
        
        for _, hrow in unique_hcps.iterrows():
            if rem_inv < fixed_quantity:
                break
            hid = hrow["hcp_id"]
            # Find candidate row for hid with candidate_quantity == fixed_quantity
            cand_row = candidate_df[(candidate_df["hcp_id"] == hid) & (candidate_df["candidate_quantity"] == fixed_quantity)]
            if not cand_row.empty:
                selected_rows.append(cand_row.iloc[0])
                rem_inv -= fixed_quantity
                
        base_df = pd.DataFrame(selected_rows) if selected_rows else pd.DataFrame(columns=candidate_df.columns)
        
        total_samples = int(base_df["candidate_quantity"].sum()) if not base_df.empty else 0
        total_cost = float(base_df["total_cost"].sum()) if not base_df.empty else 0.0
        total_profit = float(base_df["expected_profit"].sum()) if not base_df.empty else 0.0
        total_inc_rx = float(base_df["incremental_rx"].sum()) if not base_df.empty else 0.0
        roi = total_profit / total_cost if total_cost > 0 else 0.0
        
        summary = {
            "total_allocated_hcps": len(base_df),
            "total_samples_allocated": total_samples,
            "total_cost": round(total_cost, 2),
            "predicted_incremental_rx": round(total_inc_rx, 2),
            "expected_profit": round(total_profit, 2),
            "expected_roi": round(roi, 4)
        }
        return base_df, summary

    def compare_ai_vs_baseline(
        self,
        ai_summary: Dict[str, Any],
        baseline_summary: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Computes comparative performance delta between AI OR-Tools allocation and Baseline allocation.
        """
        delta_profit = ai_summary["expected_profit"] - baseline_summary["expected_profit"]
        delta_rx = ai_summary["predicted_incremental_rx"] - baseline_summary["predicted_incremental_rx"]
        
        roi_gain_pct = (ai_summary["expected_roi"] - baseline_summary["expected_roi"]) * 100.0
        profit_gain_pct = (delta_profit / baseline_summary["expected_profit"] * 100.0) if baseline_summary["expected_profit"] > 0 else 100.0
        
        return {
            "ai_expected_profit": ai_summary["expected_profit"],
            "baseline_expected_profit": baseline_summary["expected_profit"],
            "profit_improvement": round(delta_profit, 2),
            "profit_improvement_pct": round(profit_gain_pct, 2),
            
            "ai_incremental_rx": ai_summary["predicted_incremental_rx"],
            "baseline_incremental_rx": baseline_summary["predicted_incremental_rx"],
            "rx_improvement": round(delta_rx, 2),
            
            "ai_expected_roi_pct": round(ai_summary["expected_roi"] * 100.0, 2),
            "baseline_expected_roi_pct": round(baseline_summary["expected_roi"] * 100.0, 2),
            "roi_improvement_percentage_points": round(roi_gain_pct, 2)
        }
