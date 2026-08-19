# Model Documentation & Specifications

## 1. Medicine Similarity Engine
- **Method**: Sentence Transformers (`all-MiniLM-L6-v2`) + Cosine Similarity.
- **Input Corpus**: Formatted metadata template containing therapeutic area, indication, drug class, active ingredient, target specialty, dosage form, strength, description, and generic name.
- **Cosine Similarity**: Exact cosine similarity between normalized 384-dimensional sentence vectors.
- **Cold Start Transition**:
  - Month 0-1: 100% similarity-weighted comparable historical performance.
  - Month 1-3: Blended demand ($w \cdot \text{own\_history} + (1-w) \cdot \text{similarity\_demand}$).
  - Month 3+: Direct own-history demand forecasting model.

## 2. Demand Forecasting Model
- **Algorithm**: XGBoost Regressor (`xgb.XGBRegressor`).
- **Target**: Next-period `units_sold` at `medicine_id x location_id x period` grain.
- **Features**: Lags 1-3, Rolling MAs (3 & 6 months), Growth rates (1m & 3m), Trend index, Month, Quarter.
- **Split**: Chronological 70% Train, 15% Validation, 15% Test.
- **Baselines**: Evaluated against Last-Period Demand and 3-Month Moving Average.

## 3. Rx Response Model
- **Algorithm**: XGBoost Regressor (`xgb.XGBRegressor`).
- **Training Integrity**: Trained **ONLY on observed historical distributions & future observed Rx** ($T \rightarrow T+1$). Candidate quantities are evaluated strictly at inference time.
- **Features**: `samples_given`, `current_rx`, `patient_volume`, `experience_years`.
- **Target**: `future_rx` (observed Rx volume in month $T+1$).
- **Incremental Rx Calculation**: $\Delta \text{Rx}_{h, m, q} = \text{predicted\_rx}(q) - \text{baseline\_rx}$.
- **Saturation Check**: Evaluates marginal response $\text{marginal\_rx}(q) = \text{predicted\_rx}(q) - \text{predicted\_rx}(\text{prev\_q})$ to inspect diminishing returns.
