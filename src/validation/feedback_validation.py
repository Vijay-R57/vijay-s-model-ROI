import json
import shutil
from pathlib import Path
from typing import Dict, Any
from src.feedback.outcome_processor import OutcomeProcessor
from src.utils.logger import logger

def run_feedback_validation(project_root: str = "c:/ALONE") -> Dict[str, Any]:
    logger.info("Executing Validation #12 — Feedback Loop & Retraining Threshold Audit...")
    root = Path(project_root)
    metrics_dir = root / "validation" / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. Case A: 49 outcomes + High MAPE (0.35) -> Expect NO RETRAIN
    temp_dir_a = root / "validation" / "audit_logs" / "temp_feedback_a"
    if temp_dir_a.exists():
        shutil.rmtree(temp_dir_a)
    proc_a = OutcomeProcessor(feedback_dir=str(temp_dir_a))
    
    for i in range(49):
        proc_a.process_actual_outcome(
            allocation_id=f"ALLOC_A_{i}",
            actual_data={"medicine_id": "MED001", "hcp_id": f"HCP{i}", "actual_quantity": 50, "predicted_rx": 10.0, "actual_rx": 15.0, "predicted_roi": 1.0}
        )
    eval_a = proc_a.evaluate_retraining_trigger()
    case_a_passed = bool(not eval_a["should_retrain"] and eval_a["total_outcomes_evaluated"] == 49)
    
    # 2. Case B: 50 outcomes + Low MAPE (0.05) -> Expect NO RETRAIN
    temp_dir_b = root / "validation" / "audit_logs" / "temp_feedback_b"
    if temp_dir_b.exists():
        shutil.rmtree(temp_dir_b)
    proc_b = OutcomeProcessor(feedback_dir=str(temp_dir_b))
    
    for i in range(50):
        proc_b.process_actual_outcome(
            allocation_id=f"ALLOC_B_{i}",
            actual_data={"medicine_id": "MED001", "hcp_id": f"HCP{i}", "actual_quantity": 50, "predicted_rx": 10.0, "actual_rx": 10.5, "predicted_roi": 1.0}
        )
    eval_b = proc_b.evaluate_retraining_trigger()
    case_b_passed = bool(not eval_b["should_retrain"] and eval_b["total_outcomes_evaluated"] == 50)
    
    # 3. Case C: 50 outcomes + High MAPE (0.35) -> Expect RETRAIN TRIGGERED
    temp_dir_c = root / "validation" / "audit_logs" / "temp_feedback_c"
    if temp_dir_c.exists():
        shutil.rmtree(temp_dir_c)
    proc_c = OutcomeProcessor(feedback_dir=str(temp_dir_c))
    
    for i in range(50):
        proc_c.process_actual_outcome(
            allocation_id=f"ALLOC_C_{i}",
            actual_data={"medicine_id": "MED001", "hcp_id": f"HCP{i}", "actual_quantity": 50, "predicted_rx": 10.0, "actual_rx": 15.0, "predicted_roi": 1.0}
        )
    eval_c = proc_c.evaluate_retraining_trigger()
    case_c_passed = bool(eval_c["should_retrain"] and eval_c["total_outcomes_evaluated"] == 50)
    
    # Clean up temp directories
    for tdir in [temp_dir_a, temp_dir_b, temp_dir_c]:
        if tdir.exists():
            shutil.rmtree(tdir)
            
    feedback_metrics = {
        "case_a_insufficient_outcomes": {"outcomes_count": 49, "expected_retrain": False, "actual_retrain": eval_a["should_retrain"], "passed": case_a_passed},
        "case_b_acceptable_error": {"outcomes_count": 50, "expected_retrain": False, "actual_retrain": eval_b["should_retrain"], "passed": case_b_passed},
        "case_c_threshold_triggered": {"outcomes_count": 50, "expected_retrain": True, "actual_retrain": eval_c["should_retrain"], "passed": case_c_passed},
        "retraining_logic_verified": bool(case_a_passed and case_b_passed and case_c_passed)
    }
    
    with open(metrics_dir / "feedback_metrics.json", "w", encoding="utf-8") as f:
        json.dump(feedback_metrics, f, indent=2)
        
    logger.info(f"Feedback Validation Finished: Retraining logic verified: {feedback_metrics['retraining_logic_verified']}")
    return feedback_metrics
