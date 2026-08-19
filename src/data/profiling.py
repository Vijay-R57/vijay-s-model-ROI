import json
import pandas as pd
from pathlib import Path
from typing import Dict, Any
from src.utils.logger import logger

class DataProfiler:
    def __init__(self, output_dir: str = "data/processed"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def profile_all(self, dfs: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        logger.info("Generating machine-readable data profiles...")
        profile = {}
        
        for key, df in dfs.items():
            profile[key] = {
                "row_count": int(len(df)),
                "column_count": int(len(df.columns)),
                "null_percentages": {col: float(df[col].isnull().mean()) for col in df.columns},
                "unique_counts": {col: int(df[col].nunique()) for col in df.columns}
            }
            
        profile_path = self.output_dir / "data_profile.json"
        with open(profile_path, "w", encoding="utf-8") as f:
            json.dump(profile, f, indent=2)
            
        logger.info(f"Data profile saved to {profile_path}")
        return profile
