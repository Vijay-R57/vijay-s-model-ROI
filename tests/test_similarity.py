import pytest
import pandas as pd
from src.features.medicine_features import construct_medicine_text_representation
from src.models.similarity_engine import MedicineSimilarityEngine
from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor

def test_medicine_text_construction():
    med_info = {
        "therapeutic_area": "Cardiology",
        "indication": "Hypertension",
        "drug_class": "ACE Inhibitor",
        "active_ingredient": "Lisinopril",
        "target_specialty": "Cardiology",
        "dosage_form": "Tablet",
        "strength": "10 mg",
        "description": "Antihypertensive medication.",
        "generic_name": "Lisinopril"
    }
    text = construct_medicine_text_representation(med_info)
    assert "Therapeutic Area: Cardiology" in text
    assert "Active Ingredient: Lisinopril" in text

def test_similarity_engine_top_k():
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    engine = MedicineSimilarityEngine()
    engine.fit_and_cache(dfs["medicines"])
    
    sample_med = dfs["medicines"].iloc[0].to_dict()
    top_k = engine.get_top_k_similar(sample_med, top_k=3, threshold=0.10)
    
    assert len(top_k) <= 3
    for r in top_k:
        assert "similarity_score" in r
        assert 0.0 <= r["similarity_score"] <= 1.0
