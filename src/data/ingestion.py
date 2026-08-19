import os
import glob
import pandas as pd
from pathlib import Path
from typing import Dict
from src.utils.logger import logger

class RawDataIngestion:
    def __init__(self, raw_dir: str = "data/raw"):
        self.raw_dir = Path(raw_dir)
        
    def find_file(self, pattern: str) -> Path:
        matches = list(self.raw_dir.glob(pattern))
        if not matches:
            raise FileNotFoundError(f"No file matching {pattern} found in {self.raw_dir}")
        return matches[0]

    def load_all_raw_data(self) -> Dict[str, pd.DataFrame]:
        logger.info(f"Ingesting raw CSV files from {self.raw_dir}...")
        
        file_mapping = {
            "locations": "*location_master*.csv",
            "hospitals": "*hospital_master*.csv",
            "hcps": "*hcp_master*.csv",
            "medicines": "*medicine_master*.csv",
            "rx": "*historical_rx*.csv",
            "sales": "*historical_sales*.csv",
            "samples": "*sample_distribution_history*.csv"
        }
        
        raw_dfs = {}
        for key, pattern in file_mapping.items():
            filepath = self.find_file(pattern)
            logger.info(f"Loading {key} from {filepath.name}...")
            df = pd.read_csv(filepath, encoding="utf-8", low_memory=False)
            raw_dfs[key] = df
            logger.info(f"  Loaded {len(df)} rows, {len(df.columns)} columns.")
            
        return raw_dfs
