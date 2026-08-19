# State 3C UI to API Mapping Specification

**Authoritative Backend Contract**: [`docs/API_CONTRACT.md`](file:///c:/ALONE/docs/API_CONTRACT.md)  
**Frontend Service Layer**: `frontend/src/api/client.ts`  

---

## Screen to API Endpoint Mapping Matrix

| UI Screen | UI Action | Trigger Endpoint | Request Payload | Response Model | Rendered Component |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Screen 1 — Summary Dashboard** | Load Initial Summary | `GET /medicines`<br />`GET /model-status` | None | `MedicineInfo[]`<br />`ModelStatusResponse` | `Screen1Dashboard` |
| **Screen 2 — New Medicine Flow** | Submit Launch Attributes & Solve MIP | `POST /allocation/optimize` | `MedicineInfoSchema`<br />`max_inventory`, `max_budget` | `OptimizationResponse` | `Screen2NewMedicine` |
| **Screen 3 — Existing Medicine** | Select Medicine ID & Load Forecast | `GET /medicines/{id}/forecast`<br />`GET /medicines/{id}/eligible-hcps` | Path `medicine_id` | `demand_forecast_units`<br />`hcps` list | `Screen3ExistingMedicine` |
| **Screen 4 — Similarity Explorer** | Calculate Cosine Embeddings Match | `POST /new-medicine/similarity` | `MedicineInfoSchema`<br />`top_k`, `threshold` | `top_k_similar_medicines` | `Screen4SimilarityExplorer` |
| **Screen 5 — Allocation Recommendation** | Compare AI vs Baseline Strategy | `POST /allocation/optimize` | `MedicineInfoSchema`<br />`max_inventory`, `max_budget` | `OptimizationResponse` (AI vs Baseline profit uplift) | `Screen5AllocationRecommendation` |
| **Screen 6 — What-If Simulator** | Adjust Inventory & Budget Sliders | `POST /allocation/what-if` | `MedicineInfoSchema`<br />`scenario_params` | `WhatIfResponse` (Non-mutating) | `Screen6WhatIfSimulator` |
| **Screen 7 — Explainability & Governance** | Load Model Governance Metadata | `GET /model-status` | None | `ModelStatusResponse` | `Screen7ExplainabilityGovernance` |

---

## UI State Handling Principles

1. **Loading State**: Rendered during asynchronous API fetch with non-intrusive loading indicators.
2. **Success State**: Renders real API data dynamically. No hardcoded or fabricated numbers.
3. **Empty State**: Renders controlled user-friendly notice (e.g., "No eligible HCPs found for selected medicine").
4. **Error State**: Captures API failure gracefully without exposing internal stack traces.
