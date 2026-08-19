import pandas as pd
from typing import Dict, Tuple, Any
from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.features.sales_features import SalesFeatureGenerator
from src.utils.logger import logger

_GLOBAL_CACHE: Dict[str, Any] = {}

def get_cached_data() -> Tuple[Dict[str, pd.DataFrame], pd.DataFrame]:
    """
    Returns preprocessed DataFrames and sales features cached in memory.
    Ingests and computes only once upon first invocation.
    """
    global _GLOBAL_CACHE
    if "dfs" not in _GLOBAL_CACHE or "sales_feat" not in _GLOBAL_CACHE:
        logger.info("Initializing in-memory data and feature cache...")
        raw_ingestion = RawDataIngestion()
        raw_dfs = raw_ingestion.load_all_raw_data()
        preprocessor = DataPreprocessor()
        dfs = preprocessor.preprocess_and_load(raw_dfs)
        
        sales_gen = SalesFeatureGenerator(dfs["sales"])
        sales_feat = sales_gen.generate_features()
        
        _GLOBAL_CACHE["dfs"] = dfs
        _GLOBAL_CACHE["sales_feat"] = sales_feat
        logger.info("In-memory data and feature cache initialized successfully.")
        
    return _GLOBAL_CACHE["dfs"], _GLOBAL_CACHE["sales_feat"]
