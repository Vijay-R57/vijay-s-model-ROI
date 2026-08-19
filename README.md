# Antigravity — End-to-End Pharmaceutical Sample Allocation AI System

Production-oriented, modular decision support and intelligence platform designed to optimize medicine sample allocation to Healthcare Professionals (HCPs) and locations, maximizing expected incremental business value and ROI under real-world constraints.

---

## 🌟 Key Features

- **Phase 1 (New Medicine / Cold Start)**:
  - Categorizes new medicine metadata (General vs Specialized).
  - Uses **Sentence Transformers (`all-MiniLM-L6-v2`)** & **Cosine Similarity** to select Top-K comparable medicines.
  - Calculates location-aware initial demand estimates based on similarity-weighted historical performance.
  - Scores medicine-specific HCP potential.
  - Predicts incremental Rx response and optimizes allocation using **OR-Tools MIP**.

- **Phase 2 (Existing Medicine)**:
  - Time-series lag/rolling feature engineering.
  - Chronologically split **XGBoost Demand Forecasting**.
  - Medicine-specific HCP potential scoring.
  - **XGBoost Rx Response Model** (trained strictly on observed allocations & future Rx).
  - Financial ROI calculations & **OR-Tools MIP Optimization**.

- **What-If Scenario Simulator**:
  - Non-mutating simulation of custom inventory limits, budget caps, location filters, or allocation objectives.
  - Delta comparison against baseline strategies.

- **Outcome Feedback & Retraining Framework**:
  - Monitors prediction errors (MAE, MAPE) on approved execution outcomes.
  - Automatically triggers model retraining when error drift exceeds configured tolerances.

- **FastAPI REST Service & CLI Pipeline**:
  - Clean REST API endpoints.
  - Single-command E2E execution script (`python scripts/run_end_to_end.py`).

---

## 🚀 Quickstart Guide

### 1. Requirements & Setup
```bash
python -m pip install pandas numpy xgboost ortools scikit-learn sentence-transformers torch fastapi uvicorn pydantic sqlalchemy pytest
```

### 2. Validate Data & Profile
```bash
python scripts/validate_data.py
```

### 3. Train All Machine Learning Models
```bash
python scripts/train_all.py
```

### 4. Run Single-Command End-to-End Demonstration
```bash
python scripts/run_end_to_end.py
```

### 5. Launch FastAPI REST Server
```bash
uvicorn src.api.main:app --reload --port 8000
```
Visit `http://localhost:8000/docs` to view interactive OpenAPI documentation.

### 6. Run Test Suite
```bash
python -m pytest tests/
```

---

## 📁 System Architecture Overview

```text
data/raw/ ──> Validation ──> SQLite DB ──> Feature Engineering ──> Models (Similarity/XGBoost)
                                                                            │
                                                                            ▼
Outputs ◄── Feedback Loop ◄── Execution ◄── What-If / OR-Tools Solver ◄─────┘
```

For detailed architecture details, consult [ARCHITECTURE.md](file:///c:/ALONE/ARCHITECTURE.md).
