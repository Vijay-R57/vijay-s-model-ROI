import pandas as pd
from typing import Dict, Any
from src.data.data_cache import get_cached_data
from src.models.similarity_engine import MedicineSimilarityEngine
from src.features.comparable_performance import ComparablePerformanceEngine
from src.features.hcp_features import HCPEligibilityEngine, HCPPotentialEngine
from src.models.rx_response_model import RxResponseModel
from src.optimization.roi_engine import ROIEngine
from src.optimization.candidate_generator import CandidateGenerator
from src.optimization.allocation_optimizer import AllocationOptimizer
from src.utils.logger import logger

class NewMedicineService:
    def __init__(
        self,
        similarity_engine: MedicineSimilarityEngine = None,
        rx_model: RxResponseModel = None,
        config: Dict[str, Any] = None
    ):
        self.similarity_engine = similarity_engine or MedicineSimilarityEngine(config)
        self.rx_model = rx_model or RxResponseModel(config)
        
    def execute_phase_1(
        self,
        medicine_info: Dict[str, Any],
        max_inventory: int = 10000,
        max_budget: float = 30000.0,
        financial_params: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Phase 1: End-to-End Workflow for New Medicine (Cold Start).
        """
        logger.info(f"Executing Phase 1 (New Medicine) for: {medicine_info.get('medicine_name', 'New Medicine')}...")
        
        # Load preprocessed frames from cache
        dfs, _ = get_cached_data()
        
        # --- REMEDIATION RULE 3: Auto-promote medicine_category in service layer ---
        # This covers direct Python calls (not via API) that do not pass through
        # the MedicineInfoSchema Pydantic validator.
        SPECIALIZED_TAs = {
            "cardiology", "oncology", "neurology", "psychiatry", "dermatology",
            "orthopedics", "ophthalmology", "gastroenterology", "endocrinology",
            "pulmonology", "rheumatology", "nephrology", "urology", "gynecology",
            "pediatrics", "hematology", "infectious disease", "allergy", "immunology"
        }
        enriched_medicine_info = dict(medicine_info)  # Shallow copy — never mutate caller's dict
        ta = enriched_medicine_info.get("therapeutic_area", "").strip().lower()
        ts = enriched_medicine_info.get("target_specialty", "").strip()
        current_category = str(enriched_medicine_info.get("medicine_category", "GENERAL")).upper()

        if current_category != "SPECIALIZED" and ts:
            enriched_medicine_info["medicine_category"] = "SPECIALIZED"
            logger.info(
                f"[NewMedicineService] Auto-promoted medicine_category to SPECIALIZED "
                f"(target_specialty='{ts}', therapeutic_area='{ta}')"
            )
        medicine_info = enriched_medicine_info

        # Ensure similarity engine is fitted
        if not self.similarity_engine.load_cache():
            self.similarity_engine.fit_and_cache(dfs["medicines"])
            
        # 1. Cosine Similarity via Sentence Transformers
        top_k = self.similarity_engine.get_top_k_similar(medicine_info)
        
        # 2. Location-Aware Initial Demand Estimation
        comp_engine = ComparablePerformanceEngine(dfs["rx"])
        demand_est = comp_engine.calculate_location_demand_estimates(top_k)
        
        # 3. HCP Eligibility — strict specialty filtering now enforced
        elig_engine = HCPEligibilityEngine(dfs["hcps"])
        eligible_hcps = elig_engine.get_eligible_hcps(medicine_info)
        
        # 4. Medicine-Specific HCP Potential Scoring
        pot_engine = HCPPotentialEngine(dfs["rx"])
        comp_ids = [r["similar_medicine_id"] for r in top_k]
        scored_hcps = pot_engine.calculate_potential_scores(eligible_hcps, medicine_info, comparable_med_ids=comp_ids)
        
        # 5. Rx Response & Financial ROI & OR-Tools Optimization
        roi_eng = ROIEngine(financial_params)
        cand_gen = CandidateGenerator(self.rx_model, roi_eng)
        cand_df = cand_gen.generate_candidate_table(scored_hcps, medicine_info)
        
        optimizer = AllocationOptimizer()
        ai_plan, ai_summary = optimizer.solve_allocation(cand_df, max_inventory=max_inventory, max_budget=max_budget)
        
        # 6. Baseline Allocation Comparison
        base_plan, base_summary = optimizer.calculate_baseline_allocation(cand_df, max_inventory=max_inventory)
        comparison = optimizer.compare_ai_vs_baseline(ai_summary, base_summary)
        
        return {
            "phase": "PHASE_1_NEW_MEDICINE",
            "medicine_info": medicine_info,
            "medicine_category": str(medicine_info.get("medicine_category", "GENERAL")).upper(),
            "top_k_similar_medicines": top_k,
            "initial_demand_estimate": demand_est,
            "total_eligible_hcps": len(eligible_hcps),
            "ai_allocation_summary": ai_summary,
            "baseline_allocation_summary": base_summary,
            "comparison_vs_baseline": comparison,
            "recommended_allocations": ai_plan[ai_plan["candidate_quantity"] > 0][["hcp_id", "hcp_name", "specialty", "location_id", "hcp_potential_score", "candidate_quantity", "predicted_future_rx", "baseline_rx", "incremental_rx", "expected_profit", "expected_roi"]].head(20).to_dict(orient="records")
        }
