import pandas as pd
import numpy as np
from typing import Dict
from src.utils.logger import logger
from src.data.db_session import (
    DatabaseManager, LocationModel, HospitalModel, HCPModel, MedicineModel,
    HistoricalRxModel, HistoricalSalesModel, SampleDistributionModel
)

class DataPreprocessor:
    def __init__(self, db_manager: DatabaseManager = None):
        self.db_manager = db_manager or DatabaseManager()
        
    def preprocess_and_load(self, raw_dfs: Dict[str, pd.DataFrame], force_reload: bool = False) -> Dict[str, pd.DataFrame]:
        logger.info("Preprocessing raw dataframes and persisting to relational DB...")
        processed_dfs = {}
        
        # 1. Locations
        loc_df = raw_dfs["locations"].copy()
        loc_df["population_density_index"] = loc_df["population_density_index"].astype(float)
        loc_df["healthcare_density_index"] = loc_df["healthcare_density_index"].astype(float)
        processed_dfs["locations"] = loc_df
        
        # 2. Hospitals
        hosp_df = raw_dfs["hospitals"].copy()
        hosp_df["bed_count"] = hosp_df["bed_count"].fillna(0).astype(int)
        hosp_df["patient_volume_monthly"] = hosp_df["patient_volume_monthly"].fillna(0).astype(int)
        processed_dfs["hospitals"] = hosp_df
        
        # 3. HCPs
        hcp_df = raw_dfs["hcps"].copy()
        hcp_df["experience_years"] = hcp_df["experience_years"].fillna(0).astype(int)
        hcp_df["patient_volume_monthly"] = hcp_df["patient_volume_monthly"].fillna(0).astype(int)
        processed_dfs["hcps"] = hcp_df
        
        # 4. Medicines
        med_df = raw_dfs["medicines"].copy()
        med_df["unit_price"] = med_df["unit_price"].astype(float)
        med_df["sample_unit_cost"] = med_df["sample_unit_cost"].astype(float)
        # Normalize category
        med_df["medicine_category"] = med_df["medicine_category"].map(
            lambda c: "SPECIALIZED" if str(c).upper() in ["SPECIAL", "SPECIALIZED"] else "GENERAL"
        )
        processed_dfs["medicines"] = med_df
        
        # 5. Historical Rx
        rx_df = raw_dfs["rx"].copy()
        # Parse dates to YYYY-MM-DD
        rx_df["rx_date"] = pd.to_datetime(rx_df["rx_date"], format="%d-%m-%Y", errors="coerce").dt.strftime("%Y-%m-%d")
        rx_df["rx_quantity"] = rx_df["rx_quantity"].fillna(0).astype(int)
        rx_df["new_rx_count"] = rx_df["new_rx_count"].fillna(0).astype(int)
        rx_df["repeat_rx_count"] = rx_df["repeat_rx_count"].fillna(0).astype(int)
        processed_dfs["rx"] = rx_df
        
        # 6. Historical Sales
        sales_df = raw_dfs["sales"].copy()
        sales_df["sales_date"] = pd.to_datetime(sales_df["sales_date"], errors="coerce").dt.strftime("%Y-%m-%d")
        sales_df["units_sold"] = sales_df["units_sold"].fillna(0).astype(int)
        sales_df["sales_value"] = sales_df["sales_value"].fillna(0.0).astype(float)
        sales_df["stockout_flag"] = sales_df["stockout_flag"].astype(str).str.upper() == "TRUE"
        processed_dfs["sales"] = sales_df
        
        # 7. Sample Distribution
        sample_df = raw_dfs["samples"].copy()
        sample_df["distribution_date"] = pd.to_datetime(sample_df["distribution_date"], errors="coerce").dt.strftime("%Y-%m-%d")
        sample_df["samples_allocated"] = sample_df["samples_allocated"].fillna(0).astype(int)
        sample_df["samples_distributed"] = sample_df["samples_distributed"].fillna(0).astype(int)
        processed_dfs["samples"] = sample_df
        
        # Persist to SQLite if needed
        self.db_manager.create_tables()
        engine = self.db_manager.engine
        
        # Check if locations table already populated
        try:
            from sqlalchemy import inspect
            inspector = inspect(engine)
            db_already_seeded = inspector.has_table("locations")
        except Exception:
            db_already_seeded = False
            
        if force_reload or not db_already_seeded:
            logger.info("Persisting preprocessed dataframes to SQLite...")
            loc_df.to_sql("locations", engine, if_exists="replace", index=False)
            hosp_df.to_sql("hospitals", engine, if_exists="replace", index=False)
            hcp_df.to_sql("hcps", engine, if_exists="replace", index=False)
            med_df.to_sql("medicines", engine, if_exists="replace", index=False)
            rx_df.to_sql("historical_rx", engine, if_exists="replace", index=False)
            sales_df.to_sql("historical_sales", engine, if_exists="replace", index=False)
            sample_df.to_sql("sample_distribution_history", engine, if_exists="replace", index=False)
            logger.info("Processed data persisted to SQLite successfully.")
        else:
            logger.info("SQLite DB already populated. Skipping re-writing tables.")
            
        return processed_dfs
