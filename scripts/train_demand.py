import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.features.sales_features import SalesFeatureGenerator
from src.models.demand_forecaster import DemandForecaster
from src.utils.logger import logger

def train_demand():
    logger.info("Running independent demand forecasting model training...")
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    sales_gen = SalesFeatureGenerator(dfs["sales"])
    feat_df = sales_gen.generate_features()
    
    forecaster = DemandForecaster()
    metrics = forecaster.train_and_evaluate(feat_df)
    logger.info(f"Demand model training complete. Metrics: {metrics}")
    return metrics

if __name__ == "__main__":
    train_demand()
