import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.data.validation import DataValidator
from src.data.profiling import DataProfiler
from src.utils.logger import logger

def validate_and_profile():
    logger.info("Executing raw data validation and profiling workflow...")
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    validator = DataValidator()
    val_report = validator.validate_dataset(dfs)
    
    profiler = DataProfiler()
    profile = profiler.profile_all(dfs)
    
    logger.info("Validation & Profiling complete.")
    return val_report, profile

if __name__ == "__main__":
    validate_and_profile()
