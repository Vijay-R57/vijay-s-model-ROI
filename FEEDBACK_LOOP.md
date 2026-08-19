# Feedback Loop & Model Retraining Framework

## Lifecycle Overview

```text
Recommended Allocation
        ↓
Approved Allocation
        ↓
Actual Distribution Execution
        ↓
Actual Rx / Sales Outcomes
        ↓
Prediction Error Calculation (MAE, MAPE)
        ↓
Feedback Data Persistence (`data/feedback/`)
        ↓
Retraining Evaluation Threshold Check
        ↓
Controlled Model Promotion
```

## Key Mechanisms
1. **Outcome Tracking (`src/feedback/outcome_processor.py`)**: Records actual sample quantity distributed, actual Rx observed, actual cost, revenue, and profit.
2. **Error Calculation**: Computes absolute error $| \text{actual\_rx} - \text{predicted\_rx} |$ and percentage error.
3. **Retraining Evaluation**: Evaluates cumulative MAPE across logged outcome files. If MAPE > `0.25` and at least `50` outcomes exist, model retraining is triggered.
4. **Controlled Promotion**: Retrained models are evaluated against production models on holdout sets before promotion to replace production artifacts.
