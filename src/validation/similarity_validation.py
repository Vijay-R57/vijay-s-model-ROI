import json
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Any
from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.models.similarity_engine import MedicineSimilarityEngine
from src.utils.logger import logger

def run_similarity_validation(project_root: str = "c:/ALONE") -> Dict[str, Any]:
    logger.info("Executing Validation #6 — Medicine Similarity Quality & Top-K Spot Check Audit...")
    root = Path(project_root)
    metrics_dir = root / "validation" / "metrics"
    examples_dir = root / "validation" / "examples"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    examples_dir.mkdir(parents=True, exist_ok=True)
    
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    engine = MedicineSimilarityEngine()
    if not engine.load_cache():
        engine.fit_and_cache(dfs["medicines"])
        
    sample_meds = dfs["medicines"].sample(n=5, random_state=42)
    
    topk_records = []
    semantic_records = []
    all_scores = []
    
    threshold = engine.threshold
    pass_threshold_count = 0
    fail_threshold_count = 0
    
    for _, qrow in sample_meds.iterrows():
        qdict = qrow.to_dict()
        qname = qrow["medicine_name"]
        qid = qrow["medicine_id"]
        
        top_k = engine.get_top_k_similar(qdict, top_k=5, threshold=threshold)
        
        for r in top_k:
            score = r["similarity_score"]
            all_scores.append(score)
            if score >= threshold:
                pass_threshold_count += 1
            else:
                fail_threshold_count += 1
                
            topk_records.append({
                "query_medicine_id": qid,
                "query_medicine_name": qname,
                "query_therapeutic_area": qrow["therapeutic_area"],
                **r
            })
            
            # Semantic Spot Check assessment
            ta_match = qrow["therapeutic_area"] == r["therapeutic_area"]
            spec_match = str(qrow.get("target_specialty","")).strip().lower() in str(r.get("target_specialty","")).strip().lower()
            
            semantic_records.append({
                "query_medicine": qname,
                "similar_medicine": r["similar_medicine_name"],
                "cosine_similarity": score,
                "therapeutic_area_match": ta_match,
                "specialty_match": spec_match,
                "semantic_assessment": "STRONG" if (ta_match and score >= 0.5) else ("MODERATE" if ta_match else "WEAK")
            })
            
    # Save Top-K CSV & Semantic Spot Check CSV
    pd.DataFrame(topk_records).to_csv(examples_dir / "similarity_topk_examples.csv", index=False)
    pd.DataFrame(semantic_records).to_csv(examples_dir / "semantic_spot_check.csv", index=False)
    
    sarr = np.array(all_scores)
    sim_metrics = {
        "model_name": engine.model_name,
        "embedding_dim": 384,
        "configured_threshold": threshold,
        "total_similarity_pairs_evaluated": len(sarr),
        "threshold_pass_count": pass_threshold_count,
        "threshold_fail_count": fail_threshold_count,
        "threshold_pass_percentage": round(pass_threshold_count / len(sarr) * 100.0, 2) if len(sarr) > 0 else 0.0,
        "score_distribution": {
            "min": round(float(np.min(sarr)), 4),
            "max": round(float(np.max(sarr)), 4),
            "mean": round(float(np.mean(sarr)), 4),
            "median": round(float(np.median(sarr)), 4),
            "percentiles": {
                "p25": round(float(np.percentile(sarr, 25)), 4),
                "p75": round(float(np.percentile(sarr, 75)), 4),
                "p90": round(float(np.percentile(sarr, 90)), 4)
            }
        }
    }
    
    with open(metrics_dir / "similarity_metrics.json", "w", encoding="utf-8") as f:
        json.dump(sim_metrics, f, indent=2)
        
    logger.info(f"Similarity Validation Finished: Mean Cosine Score: {sim_metrics['score_distribution']['mean']:.4f}, Threshold Pass: {sim_metrics['threshold_pass_percentage']}%")
    return sim_metrics
