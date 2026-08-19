import pandas as pd
from typing import Dict, Any
from src.data.data_cache import get_cached_data
from src.models.demand_forecaster import DemandForecaster
from src.features.hcp_features import HCPEligibilityEngine, HCPPotentialEngine
from src.models.rx_response_model import RxResponseModel
from src.optimization.roi_engine import ROIEngine
from src.optimization.candidate_generator import CandidateGenerator
from src.optimization.allocation_optimizer import AllocationOptimizer
from src.utils.logger import logger

class ExistingMedicineService:
    def __init__(
        self,
        demand_forecaster: DemandForecaster = None,
        rx_model: RxResponseModel = None,
        config: Dict[str, Any] = None
    ):
        self.demand_forecaster = demand_forecaster or DemandForecaster(config)
        self.rx_model = rx_model or RxResponseModel(config)
        
    def execute_phase_2(
        self,
        medicine_id: str,
        max_inventory: int = 15000,
        max_budget: float = 45000.0,
        financial_params: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Phase 2: End-to-End Workflow for Existing Medicine.
        """
        logger.info(f"Executing Phase 2 (Existing Medicine) for medicine_id: {medicine_id}...")
        
        # Load preprocessed frames and sales features from cache
        dfs, sales_feat = get_cached_data()
        
        # Retrieve medicine info
        med_match = dfs["medicines"][dfs["medicines"]["medicine_id"] == medicine_id]
        if med_match.empty:
            raise ValueError(f"Medicine ID {medicine_id} not found in master catalog.")
        medicine_info = med_match.iloc[0].to_dict()
        
        # 1. Demand Forecasting
        med_sales_feat = sales_feat[sales_feat["medicine_id"] == medicine_id]
        
        forecast_val = 0.0
        if not med_sales_feat.empty:
            latest_feat = med_sales_feat.iloc[[-1]]
            forecast_preds = self.demand_forecaster.predict(latest_feat)
            forecast_val = float(forecast_preds[0])
            
        # 2. HCP Eligibility & Medicine-Specific Potential
        elig_engine = HCPEligibilityEngine(dfs["hcps"])
        eligible_hcps = elig_engine.get_eligible_hcps(medicine_info)
        
        pot_engine = HCPPotentialEngine(dfs["rx"])
        scored_hcps = pot_engine.calculate_potential_scores(eligible_hcps, medicine_info)
        
        # 3. Rx Response & Financial ROI & OR-Tools Optimization
        roi_eng = ROIEngine(financial_params)
        cand_gen = CandidateGenerator(self.rx_model, roi_eng)
        cand_df = cand_gen.generate_candidate_table(scored_hcps, medicine_info)
        
        optimizer = AllocationOptimizer()
        ai_plan, ai_summary = optimizer.solve_allocation(cand_df, max_inventory=max_inventory, max_budget=max_budget)
        
        # 4. Baseline Allocation Comparison
        base_plan, base_summary = optimizer.calculate_baseline_allocation(cand_df, max_inventory=max_inventory)
        comparison = optimizer.compare_ai_vs_baseline(ai_summary, base_summary)
        
        return {
            "phase": "PHASE_2_EXISTING_MEDICINE",
            "medicine_id": medicine_id,
            "medicine_info": medicine_info,
            "demand_forecast_units": round(forecast_val, 2),
            "total_eligible_hcps": len(eligible_hcps),
            "ai_allocation_summary": ai_summary,
            "baseline_allocation_summary": base_summary,
            "comparison_vs_baseline": comparison,
            "recommended_allocations": ai_plan[ai_plan["candidate_quantity"] > 0][["hcp_id", "hcp_name", "specialty", "location_id", "hcp_potential_score", "candidate_quantity", "predicted_future_rx", "baseline_rx", "incremental_rx", "expected_profit", "expected_roi"]].head(20).to_dict(orient="records")
        }
