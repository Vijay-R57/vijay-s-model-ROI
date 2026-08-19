# Architecture Reference — Antigravity Pharmaceutical Sample Allocation AI System

## System Flow Architecture

```text
USER
 │
 ├──────────────────────────────┐
 │                              │
 ▼                              ▼
NEW MEDICINE                 EXISTING MEDICINE
PHASE 1                      PHASE 2
 │                              │
 ▼                              ▼
Medicine Information         Medicine Selection
 │                              │
 ▼                              ▼
Medicine Category            Historical Sales / Rx
 │                              │
 ▼                              ▼
Eligible HCP / Locations     Feature Engineering
 │                              │
 ▼                              ▼
Sentence Transformer         Demand Forecast
Cosine Similarity               │
 │                              │
 ▼                              │
Top-K Similar Medicines         │
 │                              │
 ▼                              │
Location Initial Demand         │
 │                              │
 └──────────────┬───────────────┘
                ▼
          Eligible HCPs
                │
                ▼
    Medicine-Specific Potential
                │
                ▼
      Rx Response Prediction
                │
                ▼
    Incremental Value & Cost
                │
                ▼
      OR-Tools Optimization
                │
                ▼
      Recommended Allocation
           /           \
          /             \
         ▼               ▼
   Execution Path    What-If Path
         │               │
         ▼               ▼
 Actual Distribution  User Scenario
         │               │
         ▼               ▼
   Actual Outcomes   Scenario Comparison
         │
         ▼
   Feedback Loop
```

## Component Descriptions

1. **Similarity Engine (`src/models/similarity_engine.py`)**: Uses Sentence Transformers (`all-MiniLM-L6-v2`) to embed deterministic text representations of medicines and computes Cosine Similarity.
2. **HCP Potential Engine (`src/features/hcp_features.py`)**: Evaluates HCP potential at the `HCP x Medicine` pair level using normalized feature weights.
3. **Demand Forecaster (`src/models/demand_forecaster.py`)**: XGBoost time-series model predicting next-period demand using lags, rolling averages, and seasonality.
4. **Rx Response Model (`src/models/rx_response_model.py`)**: XGBoost model trained strictly on observed sample allocations and observed future Rx to predict candidate sample quantity responses.
5. **Optimization Engine (`src/optimization/allocation_optimizer.py`)**: Google OR-Tools Integer Programming solver maximizing expected incremental profit under inventory, budget, and eligibility constraints.
6. **Scenario Engine (`src/scenarios/what_if_engine.py`)**: Non-mutating simulator for custom constraints and objectives.
7. **Feedback Processor (`src/feedback/outcome_processor.py`)**: Outcome logging, error metrics calculation, and retraining triggers.
