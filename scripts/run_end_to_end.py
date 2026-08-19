import sys
import json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.validate_data import validate_and_profile
from scripts.train_all import train_all
from src.services.new_medicine_service import NewMedicineService
from src.services.existing_medicine_service import ExistingMedicineService
from src.scenarios.what_if_engine import WhatIfEngine
from src.optimization.candidate_generator import CandidateGenerator
from src.optimization.allocation_optimizer import AllocationOptimizer
from src.optimization.roi_engine import ROIEngine
from src.models.rx_response_model import RxResponseModel
from src.feedback.outcome_processor import OutcomeProcessor
from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.features.hcp_features import HCPEligibilityEngine, HCPPotentialEngine
from src.utils.logger import logger

def run_end_to_end():
    logger.info("===============================================================")
    logger.info("   ANTIGRAVITY PHARMACEUTICAL SAMPLE ALLOCATION AI SYSTEM")
    logger.info("              END-TO-END PIPELINE DEMONSTRATION")
    logger.info("===============================================================")
    
    # 1. Validation & Profiling
    logger.info("\n--- STEP 1: Data Validation & Profiling ---")
    val_report, profile = validate_and_profile()
    
    # 2. Train Models
    logger.info("\n--- STEP 2: ML Model Training & Artifact Generation ---")
    train_all()
    
    # 3. Phase 1: New Medicine Allocation
    logger.info("\n--- STEP 3: Phase 1 (New Medicine / Cold Start) Execution ---")
    new_med_service = NewMedicineService()
    new_med_info = {
        "medicine_id": "MED_NEW_999",
        "medicine_name": "Antigravity CardiaCare 20mg",
        "generic_name": "CardiaCare",
        "brand_name": "Antigravity CardiaCare",
        "therapeutic_area": "Cardiovascular",
        "indication": "Management of essential hypertension and heart failure",
        "drug_class": "ACE Inhibitor",
        "active_ingredient": "CardiaCare",
        "dosage_form": "Tablet",
        "strength": "20 mg",
        "target_specialty": "Cardiology, Internal Medicine",
        "description": "Novel cardioprotective formulation for blood pressure regulation.",
        "medicine_category": "SPECIALIZED"
    }
    p1_results = new_med_service.execute_phase_1(new_med_info, max_inventory=5000, max_budget=15000.0)
    
    logger.info("Phase 1 Complete:")
    logger.info(f"  Top 1 Similar Medicine: {p1_results['top_k_similar_medicines'][0]['similar_medicine_name']} (Similarity: {p1_results['top_k_similar_medicines'][0]['similarity_score']:.4f})")
    logger.info(f"  Estimated National Demand: {p1_results['initial_demand_estimate']['national_demand']} monthly Rx")
    logger.info(f"  AI Expected Profit: ${p1_results['ai_allocation_summary']['expected_profit']:,.2f} (ROI: {p1_results['ai_allocation_summary']['expected_roi']*100:.2f}%)")
    logger.info(f"  Baseline Profit: ${p1_results['baseline_allocation_summary']['expected_profit']:,.2f} (ROI: {p1_results['baseline_allocation_summary']['expected_roi']*100:.2f}%)")
    logger.info(f"  AI Profit Improvement: +${p1_results['comparison_vs_baseline']['profit_improvement']:,.2f} (+{p1_results['comparison_vs_baseline']['profit_improvement_pct']}%)")
    
    # 4. Phase 2: Existing Medicine Allocation
    logger.info("\n--- STEP 4: Phase 2 (Existing Medicine) Execution ---")
    existing_med_service = ExistingMedicineService()
    p2_results = existing_med_service.execute_phase_2("MED001", max_inventory=8000, max_budget=24000.0)
    
    logger.info("Phase 2 Complete:")
    logger.info(f"  Forecasted Demand: {p2_results['demand_forecast_units']} units")
    logger.info(f"  AI Expected Profit: ${p2_results['ai_allocation_summary']['expected_profit']:,.2f} (ROI: {p2_results['ai_allocation_summary']['expected_roi']*100:.2f}%)")
    logger.info(f"  AI Profit Improvement: +${p2_results['comparison_vs_baseline']['profit_improvement']:,.2f} (+{p2_results['comparison_vs_baseline']['profit_improvement_pct']}%)")

    # 5. What-If Scenario Simulation
    logger.info("\n--- STEP 5: What-If Scenario Simulation ---")
    raw_ingestion = RawDataIngestion()
    raw_dfs = raw_ingestion.load_all_raw_data()
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    elig_engine = HCPEligibilityEngine(dfs["hcps"])
    eligible_hcps = elig_engine.get_eligible_hcps(new_med_info)
    pot_engine = HCPPotentialEngine(dfs["rx"])
    scored_hcps = pot_engine.calculate_potential_scores(eligible_hcps, new_med_info)
    
    rx_model = RxResponseModel()
    rx_model.load_model()
    roi_eng = ROIEngine()
    cand_gen = CandidateGenerator(rx_model, roi_eng)
    optimizer = AllocationOptimizer()
    
    what_if = WhatIfEngine(cand_gen, optimizer)
    scen_result = what_if.run_scenario(
        scored_hcps,
        new_med_info,
        scenario_params={"max_inventory": 10000, "max_budget": 30000.0, "objective": "maximize_expected_profit"}
    )
    logger.info("What-If Simulation Complete:")
    logger.info(f"  Scenario Inventory Limit: 10,000 -> Expected Profit: ${scen_result['scenario_summary']['expected_profit']:,.2f} (ROI: {scen_result['scenario_summary']['expected_roi']*100:.2f}%)")

    # 6. Feedback & Retraining Trigger Check
    logger.info("\n--- STEP 6: Outcome Feedback & Retraining Evaluation ---")
    processor = OutcomeProcessor()
    
    # Simulate logging an execution outcome
    sample_outcome = processor.process_actual_outcome(
        allocation_id="ALLOC_TEST_001",
        actual_data={
            "medicine_id": "MED001",
            "hcp_id": "HCP00001",
            "actual_quantity": 50,
            "predicted_rx": 22.0,
            "actual_rx": 24.0,
            "predicted_roi": 1.25
        }
    )
    retrain_eval = processor.evaluate_retraining_trigger()
    logger.info(f"Feedback Outcome Logged. Retrain status: {retrain_eval['reason']}")
    
    logger.info("\n===============================================================")
    logger.info("   END-TO-END PIPELINE DEMONSTRATION SUCCESSFULLY FINISHED!")
    logger.info("===============================================================")

if __name__ == "__main__":
    run_end_to_end()
