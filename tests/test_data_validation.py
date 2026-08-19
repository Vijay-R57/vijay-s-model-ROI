import pytest
import pandas as pd
from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.data.validation import DataValidator

def test_raw_data_ingestion_and_validation():
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    assert "locations" in raw_dfs
    assert "medicines" in raw_dfs
    
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    validator = DataValidator()
    report = validator.validate_dataset(dfs)
    assert report["summary"]["status"] in ["PASSED", "WARNING"]
    assert report["summary"]["total_checks"] > 0
