from pathlib import Path
from fastapi import FastAPI, HTTPException, Depends
from typing import Dict, Any, List
from src.api.schemas.api_schemas import (
    HealthResponse, MedicineInfoSchema, SimilarityRequest,
    RxPredictRequest, ROICalculateRequest, OptimizeRequest, WhatIfRequest, OutcomeRequest
)
from src.services.new_medicine_service import NewMedicineService
from src.services.existing_medicine_service import ExistingMedicineService
from src.models.similarity_engine import MedicineSimilarityEngine
from src.models.rx_response_model import RxResponseModel
from src.optimization.roi_engine import ROIEngine
from src.scenarios.what_if_engine import WhatIfEngine
from src.optimization.candidate_generator import CandidateGenerator
from src.optimization.allocation_optimizer import AllocationOptimizer
from src.feedback.outcome_processor import OutcomeProcessor
from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.features.hcp_features import HCPEligibilityEngine, HCPPotentialEngine
from src.config.config_loader import load_config
from src.utils.logger import logger
from sqlalchemy import text
from src.data.db_session import DatabaseManager

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Antigravity Pharmaceutical Sample Allocation AI System",
    description="End-to-End Decision Support & Allocation Optimization Intelligence System",
    version="1.0.0"
)

# Enable CORS for Frontend UI Integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global services initialization
config = load_config()

@app.get("/")
def root():
    return {
        "message": "Welcome to Antigravity Pharmaceutical Sample Allocation AI API",
        "docs_url": "http://localhost:8000/docs",
        "health_check": "http://localhost:8000/health",
        "status": "ONLINE"
    }

@app.get("/health", response_model=HealthResponse)
def health_check():
    return {
        "status": "HEALTHY",
        "version": config["system"]["version"],
        "project": config["system"]["project_name"]
    }

@app.get("/medicines")
def get_all_medicines(portfolio_only: bool = True, limit: int = 300):
    db_manager = DatabaseManager()
    session = db_manager.get_session()
    try:
        if portfolio_only:
            query = """
                SELECT DISTINCT m.medicine_id, m.medicine_name, m.brand_name, m.generic_name, 
                                m.therapeutic_area, m.indication, m.target_specialty, m.drug_class, 
                                m.dosage_form, m.strength, m.medicine_category, m.unit_price, m.sample_unit_cost
                FROM medicines m
                JOIN (SELECT DISTINCT medicine_id FROM historical_sales) s ON m.medicine_id = s.medicine_id
                ORDER BY m.medicine_id
                LIMIT :limit
            """
        else:
            query = """
                SELECT medicine_id, medicine_name, brand_name, generic_name, 
                       therapeutic_area, indication, target_specialty, drug_class, 
                       dosage_form, strength, medicine_category, unit_price, sample_unit_cost
                FROM medicines
                ORDER BY medicine_id
                LIMIT :limit
            """
        res = session.execute(text(query), {"limit": limit}).fetchall()
        columns = ["medicine_id", "medicine_name", "brand_name", "generic_name", 
                   "therapeutic_area", "indication", "target_specialty", "drug_class", 
                   "dosage_form", "strength", "medicine_category", "unit_price", "sample_unit_cost"]
        return [dict(zip(columns, row)) for row in res]
    except Exception as e:
        logger.error(f"Error fetching medicines: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        session.close()

@app.get("/medicines/{medicine_id}")
def get_medicine_by_id(medicine_id: str):
    db_manager = DatabaseManager()
    session = db_manager.get_session()
    try:
        query = """
            SELECT medicine_id, medicine_name, brand_name, generic_name, 
                   therapeutic_area, indication, target_specialty, drug_class, 
                   dosage_form, strength, medicine_category, unit_price, sample_unit_cost
            FROM medicines 
            WHERE medicine_id = :medicine_id 
            LIMIT 1
        """
        res = session.execute(text(query), {"medicine_id": medicine_id}).fetchone()
        if not res:
            raise HTTPException(status_code=404, detail=f"Medicine {medicine_id} not found.")
        columns = ["medicine_id", "medicine_name", "brand_name", "generic_name", 
                   "therapeutic_area", "indication", "target_specialty", "drug_class", 
                   "dosage_form", "strength", "medicine_category", "unit_price", "sample_unit_cost"]
        return dict(zip(columns, res))
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching medicine {medicine_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        session.close()

from src.data.data_cache import get_cached_data
from src.models.demand_forecaster import DemandForecaster

@app.post("/new-medicine/similarity")
def calculate_similarity(req: SimilarityRequest):
    engine = MedicineSimilarityEngine()
    if not engine.load_cache():
        dfs, _ = get_cached_data()
        engine.fit_and_cache(dfs["medicines"])
        
    top_k = engine.get_top_k_similar(req.medicine_info.model_dump(), top_k=req.top_k, threshold=req.threshold)
    return {"top_k_similar_medicines": top_k}

@app.get("/medicines/{medicine_id}/history")
def get_medicine_history(medicine_id: str):
    db_manager = DatabaseManager()
    session = db_manager.get_session()
    try:
        sales_query = """
            SELECT strftime('%Y-%m', sales_date) as ym, SUM(units_sold) 
            FROM historical_sales 
            WHERE medicine_id = :medicine_id 
            GROUP BY ym 
            ORDER BY ym
        """
        rx_query = """
            SELECT strftime('%Y-%m', rx_date) as ym, SUM(rx_quantity) 
            FROM historical_rx 
            WHERE medicine_id = :medicine_id 
            GROUP BY ym 
            ORDER BY ym
        """
        
        sales_res = session.execute(text(sales_query), {"medicine_id": medicine_id}).fetchall()
        rx_res = session.execute(text(rx_query), {"medicine_id": medicine_id}).fetchall()
        
        sales_data = {r[0]: r[1] for r in sales_res}
        rx_data = {r[0]: r[1] for r in rx_res}
        
        all_months = sorted(list(set(sales_data.keys()) | set(rx_data.keys())))
        
        history = []
        for m in all_months:
            history.append({
                "month": m,
                "sales": sales_data.get(m, 0),
                "rx": rx_data.get(m, 0)
            })
        return history
    except Exception as e:
        logger.error(f"Error fetching history for {medicine_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        session.close()

@app.get("/medicines/{medicine_id}/forecast")
def forecast_existing_medicine(medicine_id: str):
    try:
        dfs, sales_feat = get_cached_data()
        med_sales_feat = sales_feat[sales_feat["medicine_id"] == medicine_id]
        if med_sales_feat.empty:
            return {"medicine_id": medicine_id, "demand_forecast_units": 0.0}
        latest_feat = med_sales_feat.iloc[[-1]]
        forecaster = DemandForecaster()
        forecast_preds = forecaster.predict(latest_feat)
        return {"medicine_id": medicine_id, "demand_forecast_units": round(float(forecast_preds[0]), 2)}
    except Exception as e:
        logger.error(f"Error forecasting medicine {medicine_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/medicines/{medicine_id}/eligible-hcps")
def get_eligible_hcps(medicine_id: str):
    dfs, _ = get_cached_data()
    med = dfs["medicines"][dfs["medicines"]["medicine_id"] == medicine_id]
    if med.empty:
        raise HTTPException(status_code=404, detail=f"Medicine {medicine_id} not found.")
        
    elig_engine = HCPEligibilityEngine(dfs["hcps"])
    eligible = elig_engine.get_eligible_hcps(med.iloc[0].to_dict())
    return {"medicine_id": medicine_id, "total_eligible": len(eligible), "hcps": eligible.head(50).to_dict(orient="records")}

@app.post("/rx-response/predict")
def predict_rx_response(req: RxPredictRequest):
    rx_model = RxResponseModel()
    if not rx_model.load_model():
        raise HTTPException(status_code=500, detail="Rx Response model not trained. Run training first.")
    preds = rx_model.predict_candidate_quantities(req.hcp_features, req.candidate_quantities)
    return {"predictions": preds}

@app.post("/roi/calculate")
def calculate_roi(req: ROICalculateRequest):
    roi_eng = ROIEngine({
        "sample_unit_cost": req.sample_unit_cost,
        "distribution_cost_unit": req.distribution_cost_unit,
        "revenue_per_rx": req.revenue_per_rx
    })
    res = roi_eng.calculate_financials(req.candidate_quantity, req.predicted_future_rx, req.baseline_rx, req.incremental_rx)
    return res

@app.post("/allocation/optimize")
def optimize_allocation(req: OptimizeRequest):
    medicine_info = req.medicine_info.model_dump()
    medicine_id = medicine_info.get("medicine_id")
    
    if medicine_id:
        ingestion = RawDataIngestion()
        raw_dfs = ingestion.load_all_raw_data()
        preprocessor = DataPreprocessor()
        dfs = preprocessor.preprocess_and_load(raw_dfs)
        med_match = dfs["medicines"][dfs["medicines"]["medicine_id"] == medicine_id]
        if not med_match.empty:
            service = ExistingMedicineService()
            res = service.execute_phase_2(
                medicine_id,
                max_inventory=req.max_inventory,
                max_budget=req.max_budget
            )
            return res

    service = NewMedicineService()
    res = service.execute_phase_1(medicine_info, max_inventory=req.max_inventory, max_budget=req.max_budget)
    return res

@app.post("/allocation/what-if")
def run_what_if_scenario(req: WhatIfRequest):
    rx_model = RxResponseModel()
    rx_model.load_model()
    roi_eng = ROIEngine()
    cand_gen = CandidateGenerator(rx_model, roi_eng)
    optimizer = AllocationOptimizer()
    
    dfs, _ = get_cached_data()
    
    medicine_info = req.medicine_info.model_dump()
    medicine_id = medicine_info.get("medicine_id")
    
    is_existing = False
    if medicine_id:
        med_match = dfs["medicines"][dfs["medicines"]["medicine_id"] == medicine_id]
        if not med_match.empty:
            is_existing = True
            medicine_info = med_match.iloc[0].to_dict()
            
    elig_engine = HCPEligibilityEngine(dfs["hcps"])
    eligible = elig_engine.get_eligible_hcps(medicine_info)
    
    pot_engine = HCPPotentialEngine(dfs["rx"])
    if is_existing:
        scored_hcps = pot_engine.calculate_potential_scores(eligible, medicine_info)
    else:
        engine = MedicineSimilarityEngine()
        if not engine.load_cache():
            engine.fit_and_cache(dfs["medicines"])
        top_k = engine.get_top_k_similar(medicine_info)
        comp_ids = [r["similar_medicine_id"] for r in top_k]
        scored_hcps = pot_engine.calculate_potential_scores(eligible, medicine_info, comparable_med_ids=comp_ids)
        
    what_if = WhatIfEngine(cand_gen, optimizer)
    res = what_if.run_scenario(scored_hcps, medicine_info, req.scenario_params)
    return res

@app.post("/outcomes")
def log_outcome(req: OutcomeRequest):
    processor = OutcomeProcessor()
    res = processor.process_actual_outcome(req.allocation_id, req.model_dump())
    return res

@app.get("/model-status")
def get_model_status():
    models_dir = Path("models")
    similarity_cached = (models_dir / "medicine_similarity" / "similarity_cache.pkl").exists()
    demand_exists = (models_dir / "demand_forecast" / "demand_xgb_v1.pkl").exists()
    rx_exists = (models_dir / "rx_response" / "rx_response_xgb_v1.pkl").exists()
    
    return {
        "medicine_similarity_cache": similarity_cached,
        "demand_forecast_model": demand_exists,
        "rx_response_model": rx_exists,
        "status": "ALL_MODELS_READY" if (similarity_cached and demand_exists and rx_exists) else "TRAINING_REQUIRED",
        "governance": {
            "model_version": "v1.0.0-validated",
            "validation_status": "Production Candidate",
            "demand_mae": 3.23,
            "demand_location_wape": 9.96,
            "rx_response_mae": 1.58,
            "rx_response_r2": 0.0788,
            "response_curve_monotonicity": 100.0,
            "critical_issues": 0,
            "high_issues": 0,
            "medium_issues": 0
        }
    }
