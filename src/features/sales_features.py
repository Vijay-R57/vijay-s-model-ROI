import pandas as pd
import numpy as np
from typing import Tuple
from src.utils.logger import logger

class SalesFeatureGenerator:
    def __init__(self, sales_df: pd.DataFrame):
        self.sales_df = sales_df.copy()
        
    def generate_features(self) -> pd.DataFrame:
        logger.info("Generating time-series demand forecasting features...")
        df = self.sales_df.copy()
        df["period"] = pd.to_datetime(df["sales_date"]).dt.to_period("M").astype(str)
        
        # Aggregate at medicine_id x location_id x period grain
        monthly = df.groupby(["medicine_id", "location_id", "period"])["units_sold"].sum().reset_index()
        monthly = monthly.sort_values(["medicine_id", "location_id", "period"])
        
        # Grid of all medicine x location x periods to handle missing months
        meds = monthly["medicine_id"].unique()
        locs = monthly["location_id"].unique()
        periods = sorted(monthly["period"].unique())
        
        grid = pd.MultiIndex.from_product([meds, locs, periods], names=["medicine_id", "location_id", "period"]).to_frame().reset_index(drop=True)
        merged = pd.merge(grid, monthly, on=["medicine_id", "location_id", "period"], how="left").fillna({"units_sold": 0})
        
        # Generate Lags
        merged["sales_lag_1"] = merged.groupby(["medicine_id", "location_id"])["units_sold"].shift(1)
        merged["sales_lag_2"] = merged.groupby(["medicine_id", "location_id"])["units_sold"].shift(2)
        merged["sales_lag_3"] = merged.groupby(["medicine_id", "location_id"])["units_sold"].shift(3)
        
        # Rolling Moving Averages (shifted by 1 to prevent leakage)
        merged["sales_ma_3"] = merged.groupby(["medicine_id", "location_id"])["units_sold"].shift(1).rolling(3, min_periods=1).mean()
        merged["sales_ma_6"] = merged.groupby(["medicine_id", "location_id"])["units_sold"].shift(1).rolling(6, min_periods=1).mean()
        
        # Growth Rates
        merged["growth_1m"] = (merged["sales_lag_1"] - merged["sales_lag_2"]) / (merged["sales_lag_2"] + 1.0)
        merged["growth_3m"] = (merged["sales_lag_1"] - merged["sales_lag_3"]) / (merged["sales_lag_3"] + 1.0)
        
        # Trend and Seasonality
        period_dt = pd.to_datetime(merged["period"])
        merged["month"] = period_dt.dt.month
        merged["quarter"] = period_dt.dt.quarter
        
        # Trend index (numeric period ordinal)
        period_map = {p: i for i, p in enumerate(periods)}
        merged["trend"] = merged["period"].map(period_map)
        
        # Drop rows with NaN from initial lags (lags 1-3 need period >= 3)
        feature_df = merged.dropna(subset=["sales_lag_1", "sales_lag_2", "sales_lag_3"]).copy()
        
        # Target column: units_sold at period T
        feature_df["target_units_sold"] = feature_df["units_sold"]
        
        logger.info(f"Generated {len(feature_df)} feature rows for demand forecasting.")
        return feature_df
