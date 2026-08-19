import pytest
from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)

def test_api_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "HEALTHY"

def test_api_model_status_endpoint():
    response = client.get("/model-status")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ALL_MODELS_READY"
    assert "governance" in data
    assert data["governance"]["validation_status"] == "Production Candidate"
    assert data["governance"]["response_curve_monotonicity"] == 100.0

def test_api_get_medicines():
    response = client.get("/medicines")
    assert response.status_code == 200
    meds = response.json()
    assert isinstance(meds, list)
    assert len(meds) > 0

def test_api_new_medicine_similarity():
    payload = {
        "medicine_info": {
            "medicine_name": "Test CardiaCare",
            "therapeutic_area": "Cardiology",
            "indication": "Hypertension",
            "drug_class": "Antihypertensive",
            "active_ingredient": "Amlodipine",
            "target_specialty": "Cardiology, General Medicine"
        },
        "top_k": 3,
        "threshold": 0.40
    }
    response = client.post("/new-medicine/similarity", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "top_k_similar_medicines" in data
    assert len(data["top_k_similar_medicines"]) <= 3

def test_api_rx_predict():
    payload = {
        "hcp_features": {
            "hcp_id": "HCP001",
            "current_rx": 15.0,
            "patient_volume_monthly": 120,
            "experience_years": 12
        },
        "candidate_quantities": [0, 10, 25, 50, 100]
    }
    response = client.post("/rx-response/predict", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "predictions" in data
    assert len(data["predictions"]) == 5
    # Verify monotonicity
    preds = [p["predicted_future_rx"] for p in data["predictions"]]
    assert all(preds[i] <= preds[i+1] for i in range(len(preds)-1))

def test_api_roi_calculate():
    payload = {
        "candidate_quantity": 50,
        "predicted_future_rx": 20.0,
        "baseline_rx": 15.0,
        "incremental_rx": 5.0,
        "sample_unit_cost": 2.50,
        "distribution_cost_unit": 1.00,
        "revenue_per_rx": 45.00
    }
    response = client.post("/roi/calculate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "expected_profit" in data
    assert "expected_roi" in data
