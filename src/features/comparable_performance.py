import pandas as pd
import numpy as np
from typing import Dict, Any, List
from src.utils.logger import logger

class ComparablePerformanceEngine:
    def __init__(self, rx_df: pd.DataFrame):
        self.rx_df = rx_df.copy()
        
    def calculate_location_demand_estimates(
        self,
        top_k_results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Calculates similarity-weighted historical Rx demand per location
        for a new medicine based on Top-K comparable medicines.
        """
        if not top_k_results:
            return {"location_demands": {}, "national_demand": 0.0}
            
        comp_ids = [r["similar_medicine_id"] for r in top_k_results]
        sim_weights = {r["similar_medicine_id"]: r["similarity_score"] for r in top_k_results}
        
        # Filter Rx data for comparable medicines
        comp_rx = self.rx_df[self.rx_df["medicine_id"].isin(comp_ids)].copy()
        
        if comp_rx.empty:
            return {"location_demands": {}, "national_demand": 0.0}
            
        # Monthly Rx per medicine x location
        # Extract month period (YYYY-MM)
        comp_rx["period"] = pd.to_datetime(comp_rx["rx_date"]).dt.to_period("M").astype(str)
        monthly_loc_rx = comp_rx.groupby(["medicine_id", "location_id", "period"])["rx_quantity"].sum().reset_index()
        
        # Average monthly Rx per medicine x location
        avg_loc_rx = monthly_loc_rx.groupby(["medicine_id", "location_id"])["rx_quantity"].mean().reset_index()
        
        # Weighted demand per location
        location_demands = {}
        unique_locations = avg_loc_rx["location_id"].unique()
        
        for loc_id in unique_locations:
            loc_data = avg_loc_rx[avg_loc_rx["location_id"] == loc_id]
            weighted_sum = 0.0
            weight_total = 0.0
            
            for _, row in loc_data.iterrows():
                med_id = row["medicine_id"]
                rx_val = row["rx_quantity"]
                w = sim_weights.get(med_id, 0.0)
                
                weighted_sum += w * rx_val
                weight_total += w
                
            loc_est = weighted_sum / weight_total if weight_total > 0 else 0.0
            location_demands[loc_id] = round(loc_est, 2)
            
        national_demand = round(sum(location_demands.values()), 2)
        
        return {
            "location_demands": location_demands,
            "national_demand": national_demand,
            "comparable_medicines_used": comp_ids
        }
