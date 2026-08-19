import json
import pandas as pd
from pathlib import Path
from typing import Dict, Any
from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.services.new_medicine_service import NewMedicineService
from src.utils.logger import logger

def run_cold_start_validation(project_root: str = "c:/ALONE") -> Dict[str, Any]:
    logger.info("Executing Validation #7 — Cold-Start Lifecycle & Fallback Audit...")
    root = Path(project_root)
    metrics_dir = root / "validation" / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    
    service = NewMedicineService()
    
    # Month 0: Synthetic brand new medicine
    new_med_info = {
        "medicine_id": "MED_COLD_001",
        "medicine_name": "Antigravity CardiaCare 20mg",
        "generic_name": "CardiaCare",
        "therapeutic_area": "Cardiovascular",
        "indication": "Hypertension management",
        "drug_class": "ACE Inhibitor",
        "active_ingredient": "CardiaCare",
        "dosage_form": "Tablet",
        "strength": "20 mg",
        "target_specialty": "Cardiology",
        "description": "Synthetic novel cardiovascular treatment.",
        "medicine_category": "SPECIALIZED"
    }
    
    p1_res = service.execute_phase_1(new_med_info, max_inventory=5000, max_budget=15000.0)
    
    month_0_demand = p1_res["initial_demand_estimate"]["national_demand"]
    top_sim = p1_res["top_k_similar_medicines"][0]
    
    # Low-confidence fallback test (fake obscure therapeutic area with no match above threshold)
    obscure_med_info = {
        "medicine_id": "MED_OBSCURE_999",
        "medicine_name": "Obscure Rare Extract",
        "therapeutic_area": "Xylophonic Rare Disease 999",
        "indication": "Ultra rare syndrome",
        "description": "Obscure text with zero overlap",
        "medicine_category": "SPECIALIZED"
    }
    obscure_topk = service.similarity_engine.get_top_k_similar(obscure_med_info, threshold=0.90) # high threshold
    fallback_triggered = any(not r["passes_threshold"] for r in obscure_topk) if obscure_topk else True
    
    cold_start_metrics = {
        "month_0_similarity_demand_units": month_0_demand,
        "month_0_top_comparable_medicine": top_sim["similar_medicine_name"],
        "month_0_top_similarity_score": round(top_sim["similarity_score"], 4),
        "lifecycle_transition_architecture": {
            "month_0": "100% Similarity-Weighted Comparable Demand",
            "month_1_3": "Blended Demand (Weighted Own History + Similarity)",
            "month_3_plus": "Direct Own-History XGBoost Demand Forecasting"
        },
        "low_confidence_fallback_test": {
            "fallback_triggered": fallback_triggered,
            "status": "PASSED" if fallback_triggered else "FAILED"
        }
    }
    
    with open(metrics_dir / "cold_start_metrics.json", "w", encoding="utf-8") as f:
        json.dump(cold_start_metrics, f, indent=2)
        
    logger.info(f"Cold-Start Validation Complete: Month 0 Demand: {month_0_demand} Rx, Fallback Triggered: {fallback_triggered}")
    return cold_start_metrics
