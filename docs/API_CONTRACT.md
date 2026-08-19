# API Contract Specification (V1 Frozen Engine)

**System Version**: 1.0.0  
**Model Versioning**: `similarity_v1` (SentenceTransformer MiniLM-L6-v2), `demand_xgb_v1`, `rx_response_xgb_v1`  
**Base URL**: `http://localhost:8000`

---

## Endpoint Summary Table

| Endpoint | Method | Purpose | Screen Usage | Model Version |
| :--- | :--- | :--- | :--- | :--- |
| `/health` | `GET` | Health & system status | Header / Admin | `sys-v1` |
| `/medicines` | `GET` | Retrieve medicine master list | Screen 1, 3, 4 | `data-v1` |
| `/medicines/{id}` | `GET` | Retrieve single medicine metadata | Screen 3, 5 | `data-v1` |
| `/new-medicine/similarity` | `POST` | Top-K comparable medicine matching | Screen 2, 4, 7 | `similarity_v1` |
| `/medicines/{id}/forecast` | `GET` | Time-series demand forecast | Screen 3, 7 | `demand_xgb_v1` |
| `/medicines/{id}/eligible-hcps` | `GET` | Get eligible HCP list & potential scores | Screen 2, 3, 5 | `hcp_eng_v1` |
| `/rx-response/predict` | `POST` | Monotonic sample-to-Rx response curve | Screen 2, 3, 5 | `rx_response_xgb_v1` |
| `/roi/calculate` | `POST` | Incremental ROI & financial calculation | Screen 2, 3, 5 | `roi_eng_v1` |
| `/allocation/optimize` | `POST` | OR-Tools MIP multi-HCP optimization | Screen 1, 2, 5 | `ortools_mip_v1` |
| `/allocation/what-if` | `POST` | Non-mutating scenario simulation | Screen 6 | `ortools_mip_v1` |
| `/outcomes` | `POST` | Log execution outcome & feedback | Screen 1, 5 | `feedback_v1` |
| `/model-status` | `GET` | System validation status & model hashes | Screen 1, 7 | `governance_v1` |

---

## Detailed Endpoint Specifications

### 1. `GET /health`
- **Purpose**: System liveness and version check.
- **Input**: None.
- **Output**:
  ```json
  {
    "status": "HEALTHY",
    "version": "1.0.0",
    "project": "Antigravity Pharmaceutical Sample Allocation AI System"
  }
  ```

---

### 2. `POST /new-medicine/similarity`
- **Purpose**: Find Top-K comparable medicines for a new drug using SentenceTransformer embeddings.
- **Screen**: Screen 2 (New Medicine Flow), Screen 4 (Similarity Explorer), Screen 7 (Explainability).
- **Input**:
  ```json
  {
    "medicine_info": {
      "medicine_name": "CardiaCare 20mg",
      "therapeutic_area": "Cardiology",
      "indication": "Management of hypertension",
      "drug_class": "Antihypertensive",
      "active_ingredient": "Amlodipine",
      "target_specialty": "Cardiology, General Medicine",
      "dosage_form": "Tablet",
      "strength": "20mg"
    },
    "top_k": 5,
    "threshold": 0.40
  }
  ```
- **Output**:
  ```json
  {
    "top_k_similar_medicines": [
      {
        "similar_medicine_id": "MED144",
        "similar_medicine_name": "Lora30",
        "similarity_score": 0.8219,
        "rank": 1,
        "passes_threshold": true,
        "therapeutic_area": "Cardiology",
        "indication": "Management of cardiology related conditions",
        "drug_class": "Antianginal",
        "target_specialty": "Cardiology, General Medicine"
      }
    ]
  }
  ```

---

### 3. `GET /medicines/{medicine_id}/forecast`
- **Purpose**: Get XGBoost time-series demand forecast for an existing medicine.
- **Screen**: Screen 3 (Existing Medicine Flow), Screen 7 (Explainability).
- **Input**: Path parameter `medicine_id` (e.g., `"MED001"`).
- **Output**:
  ```json
  {
    "medicine_id": "MED001",
    "demand_forecast_units": 8.82,
    "model_version": "demand_xgb_v1"
  }
  ```

---

### 4. `POST /rx-response/predict`
- **Purpose**: Predict monotonic future Rx for candidate sample quantities.
- **Screen**: Screen 2 (New Medicine Flow), Screen 3 (Existing Medicine), Screen 5 (Allocation Recommendation).
- **Input**:
  ```json
  {
    "hcp_features": {
      "hcp_id": "HCP001",
      "current_rx": 15.0,
      "patient_volume_monthly": 120,
      "experience_years": 12
    },
    "candidate_quantities": [0, 10, 25, 50, 100, 150, 200]
  }
  ```
- **Output**:
  ```json
  {
    "predictions": [
      {
        "candidate_quantity": 0,
        "predicted_future_rx": 15.0,
        "baseline_rx": 15.0,
        "incremental_rx": 0.0,
        "marginal_rx": 0.0
      },
      {
        "candidate_quantity": 50,
        "predicted_future_rx": 18.25,
        "baseline_rx": 15.0,
        "incremental_rx": 3.25,
        "marginal_rx": 3.25
      }
    ]
  }
  ```

---

### 5. `POST /allocation/optimize`
- **Purpose**: Solve OR-Tools discrete Allocation MIP for a new or existing medicine.
- **Screen**: Screen 1 (Executive Summary), Screen 2 (New Medicine), Screen 5 (Allocation Recommendation).
- **Input**:
  ```json
  {
    "medicine_info": {
      "medicine_name": "CardiaCare 20mg",
      "therapeutic_area": "Cardiology",
      "target_specialty": "Cardiology, General Medicine"
    },
    "max_inventory": 5000,
    "max_budget": 15000.0
  }
  ```
- **Output**:
  ```json
  {
    "status": "OPTIMAL",
    "summary": {
      "allocated_hcps_count": 87,
      "total_samples_allocated": 4285,
      "total_expected_cost": 15000.0,
      "total_expected_incremental_rx": 645.2,
      "total_expected_profit": 22305.70,
      "overall_roi": 148.73,
      "ai_profit_improvement_over_baseline": 3896.60
    },
    "allocations": [
      {
        "hcp_id": "HCP001",
        "hcp_name": "Dr. Smith",
        "allocated_samples": 50,
        "predicted_future_rx": 18.25,
        "incremental_rx": 3.25,
        "net_profit": 245.50,
        "roi": 196.4
      }
    ]
  }
  ```

---

### 6. `POST /allocation/what-if`
- **Purpose**: Run non-mutating scenario simulation with modified inventory or budget constraints.
- **Screen**: Screen 6 (What-If Simulator).
- **Input**:
  ```json
  {
    "medicine_info": { "medicine_name": "CardiaCare 20mg", "therapeutic_area": "Cardiology" },
    "scenario_params": {
      "max_inventory": 10000,
      "max_budget": 30000.0,
      "objective": "maximize_expected_profit"
    }
  }
  ```
- **Output**:
  ```json
  {
    "scenario_params": { "max_inventory": 10000, "max_budget": 30000.0 },
    "summary": {
      "total_samples_allocated": 8570,
      "total_expected_profit": 41245.85,
      "overall_roi": 137.51,
      "incremental_profit_vs_base_scenario": 18940.15
    }
  }
  ```

---

### 7. `GET /model-status`
- **Purpose**: Expose frozen model versions, artifact hashes, and empirical validation metrics.
- **Screen**: Header / Admin, Screen 7 (Explainability & Governance).
- **Input**: None.
- **Output**:
  ```json
  {
    "medicine_similarity_cache": true,
    "demand_forecast_model": true,
    "rx_response_model": true,
    "status": "ALL_MODELS_READY",
    "governance": {
      "model_version": "v1.0.0-validated",
      "validation_status": "Production Candidate",
      "demand_mae": 3.23,
      "demand_location_wape": 9.96,
      "rx_response_mae": 1.58,
      "rx_response_r2": 0.0788,
      "response_curve_monotonicity": 100.0
    }
  }
  ```
