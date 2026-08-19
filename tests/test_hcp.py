import pytest
import pandas as pd
from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.features.hcp_features import HCPEligibilityEngine, HCPPotentialEngine

def test_hcp_eligibility_and_potential():
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    med_info = {
        "medicine_id": "MED001",
        "medicine_category": "SPECIALIZED",
        "target_specialty": "Cardiology"
    }
    
    elig_engine = HCPEligibilityEngine(dfs["hcps"])
    eligible = elig_engine.get_eligible_hcps(med_info)
    assert not eligible.empty
    
    pot_engine = HCPPotentialEngine(dfs["rx"])
    scored = pot_engine.calculate_potential_scores(eligible, med_info)
    assert "hcp_potential_score" in scored.columns
    assert (scored["hcp_potential_score"] >= 0).all()
    assert (scored["hcp_potential_score"] <= 100).all()
