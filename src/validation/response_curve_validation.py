import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from typing import Dict, Any
from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.features.hcp_features import HCPEligibilityEngine, HCPPotentialEngine
from src.models.rx_response_model import RxResponseModel
from src.utils.logger import logger

def run_response_curve_validation(project_root: str = "c:/ALONE") -> Dict[str, Any]:
    logger.info("Executing Validation #3 — Sample Quantity Response Curves & Marginal Response Audit...")
    root = Path(project_root)
    metrics_dir = root / "validation" / "metrics"
    plots_dir = root / "validation" / "plots"
    examples_dir = root / "validation" / "examples"
    
    metrics_dir.mkdir(parents=True, exist_ok=True)
    plots_dir.mkdir(parents=True, exist_ok=True)
    examples_dir.mkdir(parents=True, exist_ok=True)
    
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    rx_model = RxResponseModel()
    rx_model.load_model()
    
    # Sample representative HCPs (High, Med, Low potential)
    med_info = dfs["medicines"].iloc[0].to_dict()
    elig_engine = HCPEligibilityEngine(dfs["hcps"])
    eligible_hcps = elig_engine.get_eligible_hcps(med_info)
    pot_engine = HCPPotentialEngine(dfs["rx"])
    scored_hcps = pot_engine.calculate_potential_scores(eligible_hcps, med_info)
    
    # Select 10 representative HCPs across potential tiers
    scored_sorted = scored_hcps.sort_values("hcp_potential_score", ascending=False)
    sample_hcps = pd.concat([
        scored_sorted.head(3),
        scored_sorted.iloc[len(scored_sorted)//2 : len(scored_sorted)//2 + 4],
        scored_sorted.tail(3)
    ]).drop_duplicates(subset=["hcp_id"])
    
    candidate_grid = [0, 10, 25, 50, 100, 150, 200]
    
    all_curve_records = []
    monotonic_count = 0
    diminishing_count = 0
    non_monotonic_count = 0
    unstable_count = 0
    total_evaluated = 0
    
    plt.figure(figsize=(10, 6))
    plt_marg = plt.figure(figsize=(10, 6))
    ax_resp = plt.subplot(111)
    ax_marg = plt_marg.add_subplot(111)
    
    for _, hrow in sample_hcps.iterrows():
        hid = hrow["hcp_id"]
        hname = hrow.get("hcp_name", f"Dr. {hid}")
        pot_score = hrow["hcp_potential_score"]
        
        preds = rx_model.predict_candidate_quantities(hrow.to_dict(), candidate_grid)
        total_evaluated += 1
        
        p_rxs = [p["predicted_future_rx"] for p in preds]
        m_rxs = [p["marginal_rx"] for p in preds]
        
        # Check monotonicity
        is_monotonic = all(p_rxs[i] <= p_rxs[i+1] for i in range(len(p_rxs)-1))
        if is_monotonic:
            monotonic_count += 1
        else:
            non_monotonic_count += 1
            
        # Check diminishing returns (marginal response generally non-increasing after first step)
        if len(m_rxs) > 2:
            marg_steps = m_rxs[1:]
            is_diminishing = all(marg_steps[i] >= marg_steps[i+1] for i in range(len(marg_steps)-1))
            if is_diminishing:
                diminishing_count += 1
                
        for p in preds:
            all_curve_records.append({
                "hcp_id": hid,
                "hcp_name": hname,
                "hcp_potential_score": pot_score,
                **p
            })
            
        ax_resp.plot(candidate_grid, p_rxs, "o-", label=f"{hid} (Pot: {pot_score:.1f})")
        ax_marg.plot(candidate_grid, m_rxs, "s--", label=f"{hid} (Pot: {pot_score:.1f})")
        
    ax_resp.set_xlabel("Sample Quantity Distributed")
    ax_resp.set_ylabel("Predicted Future Rx")
    ax_resp.set_title("Response Curves: Sample Quantity vs Predicted Future Rx")
    ax_resp.legend(bbox_to_anchor=(1.05, 1), loc="upper left")
    plt.tight_layout()
    plt.savefig(plots_dir / "rx_response_curves.png", bbox_inches="tight")
    plt.close()
    
    ax_marg.set_xlabel("Sample Quantity Distributed")
    ax_marg.set_ylabel("Marginal Rx Response")
    ax_marg.set_title("Marginal Response Curves: Quantity Step vs Delta Rx")
    ax_marg.legend(bbox_to_anchor=(1.05, 1), loc="upper left")
    plt_marg.tight_layout()
    plt_marg.savefig(plots_dir / "marginal_response_curves.png", bbox_inches="tight")
    plt.close(plt_marg)
    
    # Save CSV
    curve_df = pd.DataFrame(all_curve_records)
    curve_df.to_csv(examples_dir / "response_curve_examples.csv", index=False)
    
    curve_metrics = {
        "candidate_quantity_grid": candidate_grid,
        "total_evaluated_pairs": total_evaluated,
        "monotonic_curves_count": monotonic_count,
        "monotonic_percentage": round(monotonic_count / total_evaluated * 100.0, 2) if total_evaluated > 0 else 0.0,
        "diminishing_returns_curves_count": diminishing_count,
        "diminishing_returns_percentage": round(diminishing_count / total_evaluated * 100.0, 2) if total_evaluated > 0 else 0.0,
        "non_monotonic_curves_count": non_monotonic_count,
        "unstable_curves_count": unstable_count
    }
    
    with open(metrics_dir / "response_curves.json", "w", encoding="utf-8") as f:
        json.dump(curve_metrics, f, indent=2)
        
    logger.info(f"Response Curve Validation Complete: {monotonic_count}/{total_evaluated} Monotonic, {diminishing_count}/{total_evaluated} Diminishing Returns.")
    return curve_metrics
