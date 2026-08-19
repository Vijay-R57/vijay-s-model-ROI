import pandas as pd
import numpy as np
from typing import Dict, Any
from src.utils.logger import logger

class RxResponseFeatureGenerator:
    def __init__(
        self,
        samples_df: pd.DataFrame,
        rx_df: pd.DataFrame,
        hcp_df: pd.DataFrame,
        medicine_df: pd.DataFrame
    ):
        self.samples_df = samples_df.copy()
        self.rx_df = rx_df.copy()
        self.hcp_df = hcp_df.copy()
        self.medicine_df = medicine_df.copy()
        
    def generate_training_dataset(self, response_window_months: int = 1) -> pd.DataFrame:
        """
        Builds training dataset ONLY from observed historical sample allocations
        and subsequent observed future Rx. No artificial/invented labels!
        """
        logger.info("Building Rx Response training dataset from observed historical allocations...")
        
        samp = self.samples_df.copy()
        samp["period"] = pd.to_datetime(samp["distribution_date"]).dt.to_period("M")
        
        # Monthly samples distributed per hcp_id x medicine_id x period
        monthly_samp = samp.groupby(["hcp_id", "medicine_id", "period"])["samples_distributed"].sum().reset_index()
        
        rx = self.rx_df.copy()
        rx["period"] = pd.to_datetime(rx["rx_date"]).dt.to_period("M")
        monthly_rx = rx.groupby(["hcp_id", "medicine_id", "period"])["rx_quantity"].sum().reset_index()
        
        # Join sample distributions with current period Rx and future period Rx (T + response_window)
        monthly_samp["future_period"] = monthly_samp["period"] + response_window_months
        
        # String representations for merging
        monthly_samp["period_str"] = monthly_samp["period"].astype(str)
        monthly_samp["future_period_str"] = monthly_samp["future_period"].astype(str)
        monthly_rx["period_str"] = monthly_rx["period"].astype(str)
        
        # Merge current Rx (at period T)
        m1 = pd.merge(
            monthly_samp,
            monthly_rx[["hcp_id", "medicine_id", "period_str", "rx_quantity"]],
            on=["hcp_id", "medicine_id", "period_str"],
            how="left"
        ).rename(columns={"rx_quantity": "current_rx"})
        
        # Merge future Rx (at period T + 1) -> TARGET
        m2 = pd.merge(
            m1,
            monthly_rx[["hcp_id", "medicine_id", "period_str", "rx_quantity"]],
            left_on=["hcp_id", "medicine_id", "future_period_str"],
            right_on=["hcp_id", "medicine_id", "period_str"],
            how="inner"
        ).rename(columns={"rx_quantity": "future_rx"})
        
        # Merge HCP metadata
        full_df = pd.merge(m2, self.hcp_df, on="hcp_id", how="left")
        
        # Fill missing numeric values
        full_df["current_rx"] = full_df["current_rx"].fillna(0)
        full_df["samples_given"] = full_df["samples_distributed"]
        full_df["patient_volume"] = full_df["patient_volume_monthly"].fillna(0)
        full_df["experience_years"] = full_df["experience_years"].fillna(0)
        
        # Target column: future_rx
        full_df["target_future_rx"] = full_df["future_rx"]
        
        logger.info(f"Built {len(full_df)} valid observed training samples for Rx response model.")
        return full_df
