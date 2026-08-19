# State 3B Freeze Manifest

**Backend Status**: `FROZEN`  
**Governance Tag**: `v1.0.0-validated` / `Production Candidate`  
**Execution Timestamp**: 2026-08-17 02:35:40 IST  

---

## 1. System & Architecture Freeze Scope

The backend architecture, ML training models, feature engineering pipelines, optimization objective functions, and API contracts are officially **FROZEN**.

- **API Entry Point**: [`src/api/main.py`](file:///c:/ALONE/src/api/main.py)
- **Authoritative API Contract**: [`docs/API_CONTRACT.md`](file:///c:/ALONE/docs/API_CONTRACT.md)
- **Database Engine**: Relational SQLite `data/interim/antigravity_pharmaceutical.db`
- **CORS Middleware**: Enabled (`allow_origins=["*"]`) for web client integration.

---

## 2. Frozen Model & Feature Versions

| Model Component | Implementation / Artifact | Version Tag | Governance Status |
| :--- | :--- | :--- | :--- |
| **Similarity Engine** | `SentenceTransformer("all-MiniLM-L6-v2")` | `similarity_v1` | Production Candidate |
| **Demand Forecaster** | `xgb.XGBRegressor` (100 trees, max_depth 5) | `demand_xgb_v1` | Production Candidate |
| **Rx Response Model** | `xgb.XGBRegressor` with `monotone_constraints="(1,0,0,0)"` | `rx_response_xgb_v1` | Production Candidate |
| **HCP Potential Engine** | Historical Rx volume & tier weighting | `hcp_potential_v1` | Production Candidate |
| **Allocation Optimizer** | Google OR-Tools CBC MIP Solver | `ortools_mip_v1` | Production Candidate |

---

## 3. Empirical Baseline Audit Metrics (Frozen)

- **Rx Response Model Test MAE**: `1.58 Rx`
- **Rx Response Monotonicity**: `100.0%` (Monotonic non-decreasing guaranteed)
- **Demand Forecaster Test MAE**: `3.23 units` (vs Moving Avg `3.33`)
- **Demand Forecast Location-Level WAPE**: `9.96%`
- **Demand Forecast National-Level WAPE**: `2.93%`
- **Similarity Threshold Pass Rate ($\tau = 0.40$)**: `100.0%`
- **Critical / High / Medium Issues Count**: `0 Critical, 0 High, 0 Medium`

---

## 4. Backend Regression Test Suite Status

- **Test Command**: `python -m pytest tests/`
- **Total Tests Collected**: `12`
- **Pass Count**: `12`
- **Fail Count**: `0`
- **Execution Time**: `58.86s`
- **Regression Status**: `PASS` (0 Failures)
