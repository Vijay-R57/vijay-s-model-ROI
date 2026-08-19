import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.models.similarity_engine import MedicineSimilarityEngine
from src.utils.logger import logger

def train_similarity():
    logger.info("Running independent similarity engine training & embedding caching...")
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    engine = MedicineSimilarityEngine()
    engine.fit_and_cache(dfs["medicines"])
    logger.info("Similarity engine fit and cache complete.")

if __name__ == "__main__":
    train_similarity()
