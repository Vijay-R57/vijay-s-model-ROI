import pandas as pd
from typing import Dict, Any, List
from src.models.rx_response_model import RxResponseModel
from src.optimization.roi_engine import ROIEngine
from src.utils.logger import logger

class CandidateGenerator:
    def __init__(
        self,
        rx_model: RxResponseModel,
        roi_engine: ROIEngine
    ):
        self.rx_model = rx_model
        self.roi_engine = roi_engine

    def generate_candidate_table(
        self,
        eligible_hcps_df: pd.DataFrame,
        medicine_info: Dict[str, Any],
        candidate_quantities: List[int] = None
    ) -> pd.DataFrame:
        logger.info(f"Generating candidate allocation matrix for {len(eligible_hcps_df)} eligible HCPs...")
        
        records = []
        med_id = medicine_info.get("medicine_id", "NEW_MED")
        
        for _, row in eligible_hcps_df.iterrows():
            hcp_id = row["hcp_id"]
            loc_id = row.get("location_id", "")
            hcp_pot = float(row.get("hcp_potential_score", 50.0))
            
            # Predict Rx response across candidate quantity grid
            rx_predictions = self.rx_model.predict_candidate_quantities(
                row.to_dict(),
                candidate_quantities=candidate_quantities
            )
            
            for item in rx_predictions:
                q = item["candidate_quantity"]
                p_rx = item["predicted_future_rx"]
                b_rx = item["baseline_rx"]
                inc_rx = item["incremental_rx"]
                
                fin = self.roi_engine.calculate_financials(q, p_rx, b_rx, inc_rx)
                
                records.append({
                    "hcp_id": hcp_id,
                    "hcp_name": row.get("hcp_name", f"Dr. {hcp_id}"),
                    "specialty": row.get("specialty", ""),
                    "location_id": loc_id,
                    "medicine_id": med_id,
                    "hcp_potential_score": hcp_pot,
                    "candidate_quantity": q,
                    "predicted_future_rx": p_rx,
                    "baseline_rx": b_rx,
                    "incremental_rx": inc_rx,
                    "incremental_value": fin["incremental_value"],
                    "sample_cost": fin["sample_cost"],
                    "distribution_cost": fin["distribution_cost"],
                    "total_cost": fin["total_cost"],
                    "expected_profit": fin["expected_profit"],
                    "expected_roi": fin["expected_roi"]
                })
                
        candidate_df = pd.DataFrame(records)
        logger.info(f"Generated {len(candidate_df)} total candidate allocation options.")
        return candidate_df
