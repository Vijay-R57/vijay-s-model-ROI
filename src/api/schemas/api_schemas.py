from typing import Dict, Any, List, Optional
from pydantic import BaseModel, model_validator

# Therapeutic areas that map to SPECIALIZED medicine category
SPECIALIZED_THERAPEUTIC_AREAS = {
    "cardiology", "oncology", "neurology", "psychiatry", "dermatology",
    "orthopedics", "ophthalmology", "gastroenterology", "endocrinology",
    "pulmonology", "rheumatology", "nephrology", "urology", "gynecology",
    "pediatrics", "hematology", "infectious disease", "allergy", "immunology"
}

class HealthResponse(BaseModel):
    status: str
    version: str
    project: str

class MedicineInfoSchema(BaseModel):
    medicine_id: Optional[str] = "NEW_MED"
    medicine_name: str
    generic_name: Optional[str] = ""
    brand_name: Optional[str] = ""
    therapeutic_area: str
    indication: Optional[str] = ""
    drug_class: Optional[str] = ""
    active_ingredient: Optional[str] = ""
    dosage_form: Optional[str] = ""
    strength: Optional[str] = ""
    target_specialty: Optional[str] = ""
    description: Optional[str] = ""
    medicine_category: Optional[str] = "GENERAL"

    @model_validator(mode="after")
    def auto_infer_medicine_category(self) -> "MedicineInfoSchema":
        """
        REMEDIATION RULE 3:
        Automatically promote medicine_category to SPECIALIZED when:
        (a) target_specialty is non-empty, OR
        (b) therapeutic_area is a known specialized therapeutic area.
        This ensures the HCPEligibilityEngine always applies strict filtering
        without requiring the frontend or caller to explicitly set the category.
        """
        if self.medicine_category and self.medicine_category.upper() == "SPECIALIZED":
            # Already explicitly set — keep it
            return self
        
        ta = (self.therapeutic_area or "").strip().lower()
        ts = (self.target_specialty or "").strip()
        
        if ts and ta in SPECIALIZED_THERAPEUTIC_AREAS:
            self.medicine_category = "SPECIALIZED"
        elif ts:
            # Has target specialty but TA not in known list — still treat as specialized
            self.medicine_category = "SPECIALIZED"
        
        return self

class SimilarityRequest(BaseModel):
    medicine_info: MedicineInfoSchema
    top_k: Optional[int] = 5
    threshold: Optional[float] = 0.40

class RxPredictRequest(BaseModel):
    hcp_features: Dict[str, Any]
    candidate_quantities: Optional[List[int]] = [0, 10, 25, 50, 100, 150, 200]

class ROICalculateRequest(BaseModel):
    candidate_quantity: int
    predicted_future_rx: float
    baseline_rx: float
    incremental_rx: float
    sample_unit_cost: Optional[float] = 2.50
    distribution_cost_unit: Optional[float] = 1.00
    revenue_per_rx: Optional[float] = 45.00

class OptimizeRequest(BaseModel):
    medicine_info: MedicineInfoSchema
    max_inventory: Optional[int] = 10000
    max_budget: Optional[float] = 30000.0
    objective: Optional[str] = "maximize_expected_profit"

class WhatIfRequest(BaseModel):
    medicine_info: MedicineInfoSchema
    scenario_params: Dict[str, Any]

class OutcomeRequest(BaseModel):
    allocation_id: str
    medicine_id: str
    hcp_id: str
    actual_quantity: int
    predicted_rx: float
    actual_rx: float
    predicted_roi: float
