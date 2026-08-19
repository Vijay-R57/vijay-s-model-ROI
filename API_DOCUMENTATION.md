# API Documentation — Antigravity Sample Allocation API

The API is powered by FastAPI and available at `http://localhost:8000`.

## Endpoints Summary

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Health check endpoint returning system status & version. |
| `GET` | `/medicines` | Returns list of all medicines in catalog. |
| `GET` | `/medicines/{medicine_id}` | Retrieves details for a specific medicine. |
| `POST` | `/new-medicine/similarity` | Calculates Top-K similar medicines using Sentence Transformers & Cosine Similarity. |
| `GET` | `/medicines/{medicine_id}/forecast` | Forecasts next-period demand for an existing medicine. |
| `GET` | `/medicines/{medicine_id}/eligible-hcps` | Retrieves eligible HCPs for a medicine based on category & specialty rules. |
| `POST` | `/rx-response/predict` | Evaluates predicted Rx responses across candidate sample quantities. |
| `POST` | `/roi/calculate` | Computes incremental value, cost, profit, and ROI for a candidate allocation. |
| `POST` | `/allocation/optimize` | Runs OR-Tools MIP solver to generate optimal sample allocation plan. |
| `POST` | `/allocation/what-if` | Runs non-mutating scenario simulation under custom constraints. |
| `POST` | `/outcomes` | Logs actual distribution execution outcomes for prediction error tracking. |
| `GET` | `/model-status` | Returns training and artifact status of all ML models. |
