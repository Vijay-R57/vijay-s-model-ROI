import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.features.rx_features import RxResponseFeatureGenerator
from src.models.rx_response_model import RxResponseModel
from src.utils.logger import logger

def train_rx_response():
    logger.info("Running independent Rx response model training...")
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    rx_gen = RxResponseFeatureGenerator(dfs["samples"], dfs["rx"], dfs["hcps"], dfs["medicines"])
    train_df = rx_gen.generate_training_dataset()
    
    rx_model = RxResponseModel()
    metrics = rx_model.train_and_evaluate(train_df)
    logger.info(f"Rx response model training complete. Metrics: {metrics}")
    return metrics

if __name__ == "__main__":
    train_rx_response()
