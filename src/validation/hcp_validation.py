import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from typing import Dict, Any
from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.features.hcp_features import HCPEligibilityEngine, HCPPotentialEngine
from src.utils.logger import logger

def run_hcp_validation(project_root: str = "c:/ALONE") -> Dict[str, Any]:
    logger.info("Executing Validation #5 — Medicine-Specific HCP Potential Distribution Audit...")
    root = Path(project_root)
    metrics_dir = root / "validation" / "metrics"
    plots_dir = root / "validation" / "plots"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    plots_dir.mkdir(parents=True, exist_ok=True)
    
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    pot_engine = HCPPotentialEngine(dfs["rx"])
    
    # Test on sample GENERAL and SPECIALIZED medicines
    gen_med = dfs["medicines"][dfs["medicines"]["medicine_category"] == "GENERAL"].iloc[0].to_dict()
    spec_med = dfs["medicines"][dfs["medicines"]["medicine_category"] == "SPECIALIZED"].iloc[0].to_dict()
    
    elig_engine = HCPEligibilityEngine(dfs["hcps"])
    gen_hcps = elig_engine.get_eligible_hcps(gen_med)
    spec_hcps = elig_engine.get_eligible_hcps(spec_med)
    
    gen_scored = pot_engine.calculate_potential_scores(gen_hcps, gen_med)
    spec_scored = pot_engine.calculate_potential_scores(spec_hcps, spec_med)
    
    all_scores = pd.concat([gen_scored, spec_scored])
    scores = all_scores["hcp_potential_score"].values
    
    nan_count = int(np.isnan(scores).sum())
    inf_count = int(np.isinf(scores).sum())
    range_violations = int(((scores < 0) | (scores > 100)).sum())
    std_val = float(np.std(scores))
    
    hcp_metrics = {
        "total_scored_pairs": len(scores),
        "sanity_checks": {
            "nan_count": nan_count,
            "inf_count": inf_count,
            "range_violations": range_violations,
            "zero_variance": bool(std_val == 0.0)
        },
        "overall_distribution": {
            "min": round(float(np.min(scores)), 2),
            "max": round(float(np.max(scores)), 2),
            "mean": round(float(np.mean(scores)), 2),
            "median": round(float(np.median(scores)), 2),
            "std": round(std_val, 2),
            "percentiles": {
                "p10": round(float(np.percentile(scores, 10)), 2),
                "p25": round(float(np.percentile(scores, 25)), 2),
                "p50": round(float(np.percentile(scores, 50)), 2),
                "p75": round(float(np.percentile(scores, 75)), 2),
                "p90": round(float(np.percentile(scores, 90)), 2),
                "p95": round(float(np.percentile(scores, 95)), 2)
            }
        },
        "category_comparison": {
            "general_mean": round(float(gen_scored["hcp_potential_score"].mean()), 2),
            "specialized_mean": round(float(spec_scored["hcp_potential_score"].mean()), 2)
        }
    }
    
    with open(metrics_dir / "hcp_potential_metrics.json", "w", encoding="utf-8") as f:
        json.dump(hcp_metrics, f, indent=2)
        
    # Plot Distribution
    plt.figure(figsize=(8, 6))
    plt.hist(gen_scored["hcp_potential_score"], bins=30, alpha=0.5, label="General Medicine Potential", color="blue")
    plt.hist(spec_scored["hcp_potential_score"], bins=30, alpha=0.5, label="Specialized Medicine Potential", color="green")
    plt.xlabel("HCP Potential Score (0-100)")
    plt.ylabel("HCP Count")
    plt.title("HCP Potential Score Distribution")
    plt.legend()
    plt.tight_layout()
    plt.savefig(plots_dir / "hcp_potential_distribution.png")
    plt.close()
    
    logger.info(f"HCP Potential Validation Complete: Mean Score: {hcp_metrics['overall_distribution']['mean']:.2f}, Std: {hcp_metrics['overall_distribution']['std']:.2f}, NaN: {nan_count}")
    return hcp_metrics
