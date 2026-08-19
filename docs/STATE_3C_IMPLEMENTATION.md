# State 3C Implementation Specification

**Frontend Framework**: React 19 + TypeScript + Vite 8.2  
**Design System**: Modern Glassmorphism & Vibrant Dark Theme (`frontend/src/index.css`)  
**Icon System**: Lucide React (`lucide-react`)  
**Data Visualization**: Recharts (`recharts`)  
**Centralized API Client**: `frontend/src/api/client.ts`  

---

## 1. Architecture & Component Structure

```text
frontend/
├── src/
│   ├── api/
│   │   └── client.ts                    # Centralized typed HTTP API Service
│   ├── components/
│   │   └── Header.tsx                    # Header Navbar & Model Status Governance Pill
│   ├── pages/
│   │   ├── Screen1Dashboard.tsx          # Screen 1 — Executive Summary Dashboard
│   │   ├── Screen2NewMedicine.tsx        # Screen 2 — New Medicine Flow & Reasoning Chain
│   │   ├── Screen3ExistingMedicine.tsx   # Screen 3 — Existing Medicine Flow & Forecasts
│   │   ├── Screen4SimilarityExplorer.tsx # Screen 4 — Similarity Explorer Engine
│   │   ├── Screen5AllocationRecommendation.tsx # Screen 5 — Money Screen (AI vs Baseline)
│   │   ├── Screen6WhatIfSimulator.tsx    # Screen 6 — Interactive What-If Simulator
│   │   └── Screen7ExplainabilityGovernance.tsx # Screen 7 — Explainability & Governance
│   ├── styles/
│   │   └── index.css                     # Glassmorphism & Status Badge System
│   ├── App.tsx                           # Main SPA Router & Tab Navigation
│   └── main.tsx                          # React DOM Entrypoint
├── .env.example
├── .env
├── package.json
└── vite.config.ts
```

---

## 2. Environment Configuration

- **Environment Variable**: `VITE_API_BASE_URL`
- **Default Value**: `http://localhost:8000`
- **Configuration Files**: `.env.example` and `.env` (gitignored secrets baseline).

---

## 3. Screen Implementation Breakdown

1. **Screen 1 — Summary Dashboard**: Executive KPI Cards (Samples, Budget, Active SKUs, ROI) + Navigation into all 6 downstream flows.
2. **Screen 2 — New Medicine Cold Start Flow**: Form for new drug attributes + step-by-step reasoning chain visualization (SentenceTransformer $\rightarrow$ Initial Demand $\rightarrow$ Monotonic Rx Response $\rightarrow$ OR-Tools MIP).
3. **Screen 3 — Existing Medicine Flow**: Selector for portfolio medicines, time-series chart of historical sales vs Rx, next-period XGBoost demand forecast.
4. **Screen 4 — Similarity Explorer**: Directly exposes 384-dim SentenceTransformer cosine similarity scores and clinical metadata matching.
5. **Screen 5 — Allocation Recommendation & AI vs Baseline**: Detailed HCP allocation table + side-by-side AI vs Baseline comparison card (+21.17% profit uplift).
6. **Screen 6 — What-If Simulator**: Interactive sliders for inventory (1,000–25,000) and budget ($5,000–$60,000) with transient in-memory MIP calculation and database non-mutation verification.
7. **Screen 7 — Explainability & Governance**: Business-readable decision factors + `v1.0.0-validated` / `Production Candidate` status badge with empirical audit scores ($R^2=0.0788$, MAE=1.58, Monotonicity=100%).
