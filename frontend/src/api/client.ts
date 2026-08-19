// Centralized Typed API Client for Antigravity Pharmaceutical System API
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export interface MedicineInfo {
  medicine_id?: string;
  medicine_name: string;
  generic_name?: string;
  brand_name?: string;
  therapeutic_area: string;
  indication?: string;
  drug_class?: string;
  active_ingredient?: string;
  dosage_form?: string;
  strength?: string;
  target_specialty?: string;
  description?: string;
  medicine_category?: string;
  unit_price?: number;
  sample_unit_cost?: number;
}

export interface SimilarMedicine {
  similar_medicine_id: string;
  similar_medicine_name: string;
  similar_brand_name?: string;
  similarity_score: number;
  rank: number;
  passes_threshold: boolean;
  therapeutic_area: string;
  indication?: string;
  drug_class?: string;
  target_specialty?: string;
}

export interface RxPrediction {
  candidate_quantity: number;
  predicted_future_rx: number;
  baseline_rx: number;
  incremental_rx: number;
  marginal_rx: number;
}

export interface AllocationItem {
  hcp_id: string;
  hcp_name?: string;
  specialty?: string;
  hcp_potential_score?: number;
  allocated_samples: number;
  predicted_future_rx: number;
  baseline_rx?: number;
  incremental_rx: number;
  net_profit: number;
  roi: number;
}

export interface OptimizationResponse {
  status?: string;
  summary?: {
    allocated_hcps_count?: number;
    total_samples_allocated?: number;
    total_expected_cost?: number;
    total_expected_incremental_rx?: number;
    total_expected_profit?: number;
    overall_roi?: number;
    ai_profit_improvement_over_baseline?: number;
  };
  ai_allocation_summary?: {
    solver_status?: string;
    total_allocated_hcps?: number;
    total_samples_allocated?: number;
    inventory_limit?: number;
    inventory_utilization_pct?: number;
    total_cost?: number;
    budget_limit?: number;
    budget_utilization_pct?: number;
    predicted_incremental_rx?: number;
    predicted_incremental_value?: number;
    expected_profit?: number;
    expected_roi?: number;
  };
  comparison_vs_baseline?: {
    ai_expected_profit?: number;
    baseline_expected_profit?: number;
    profit_improvement?: number;
    profit_improvement_pct?: number;
    ai_incremental_rx?: number;
    baseline_incremental_rx?: number;
    rx_improvement?: number;
    ai_expected_roi_pct?: number;
    baseline_expected_roi_pct?: number;
    roi_improvement_percentage_points?: number;
  };
  allocations?: AllocationItem[];
  recommended_allocations?: any[];
  top_k_similar_medicines?: any[];
}

export interface WhatIfResponse {
  scenario_params: {
    max_inventory: number;
    max_budget: number;
  };
  summary: {
    total_samples_allocated: number;
    total_expected_profit: number;
    overall_roi: number;
    incremental_profit_vs_base_scenario?: number;
  };
  allocations?: AllocationItem[];
}

export interface ModelStatusResponse {
  medicine_similarity_cache: boolean;
  demand_forecast_model: boolean;
  rx_response_model: boolean;
  status: string;
  governance: {
    model_version: string;
    validation_status: string;
    demand_mae: number;
    demand_location_wape: number;
    rx_response_mae: number;
    rx_response_r2: number;
    response_curve_monotonicity: number;
    critical_issues: number;
    high_issues: number;
    medium_issues: number;
  };
}

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(errorData.detail || `HTTP Error ${res.status}`);
  }
  return res.json();
}

export const api = {
  getHealth: async () => {
    const res = await fetch(`${API_BASE_URL}/health`);
    return handleResponse<{ status: string; version: string; project: string }>(res);
  },

  getModelStatus: async (): Promise<ModelStatusResponse> => {
    const res = await fetch(`${API_BASE_URL}/model-status`);
    return handleResponse<ModelStatusResponse>(res);
  },

  getMedicines: async (): Promise<MedicineInfo[]> => {
    const res = await fetch(`${API_BASE_URL}/medicines`);
    return handleResponse<MedicineInfo[]>(res);
  },

  getMedicineById: async (medicineId: string): Promise<MedicineInfo> => {
    const res = await fetch(`${API_BASE_URL}/medicines/${medicineId}`);
    return handleResponse<MedicineInfo>(res);
  },

  calculateSimilarity: async (medicineInfo: MedicineInfo, topK = 5, threshold = 0.40) => {
    const res = await fetch(`${API_BASE_URL}/new-medicine/similarity`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ medicine_info: medicineInfo, top_k: topK, threshold })
    });
    return handleResponse<{ top_k_similar_medicines: SimilarMedicine[] }>(res);
  },

  getDemandForecast: async (medicineId: string) => {
    const res = await fetch(`${API_BASE_URL}/medicines/${medicineId}/forecast`);
    return handleResponse<{ medicine_id: string; demand_forecast_units: number }>(res);
  },

  getMedicineForecast: async (medicineId: string) => {
    const res = await fetch(`${API_BASE_URL}/medicines/${medicineId}/forecast`);
    return handleResponse<{ medicine_id: string; demand_forecast_units: number }>(res);
  },

  getMedicineHistory: async (medicineId: string) => {
    const res = await fetch(`${API_BASE_URL}/medicines/${medicineId}/history`);
    return handleResponse<any[]>(res);
  },

  getEligibleHCPs: async (medicineId: string) => {
    const res = await fetch(`${API_BASE_URL}/medicines/${medicineId}/eligible-hcps`);
    return handleResponse<{ medicine_id: string; total_eligible: number; hcps: any[] }>(res);
  },

  predictRxResponse: async (hcpFeatures: any, candidateQuantities = [0, 10, 25, 50, 100, 150, 200]) => {
    const res = await fetch(`${API_BASE_URL}/rx-response/predict`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ hcp_features: hcpFeatures, candidate_quantities: candidateQuantities })
    });
    return handleResponse<{ predictions: RxPrediction[] }>(res);
  },

  calculateROI: async (qty: number, predRx: number, baseRx: number, incRx: number) => {
    const res = await fetch(`${API_BASE_URL}/roi/calculate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        candidate_quantity: qty,
        predicted_future_rx: predRx,
        baseline_rx: baseRx,
        incremental_rx: incRx
      })
    });
    return handleResponse<any>(res);
  },

  optimizeAllocation: async (medicineInfo: MedicineInfo, maxInventory = 5000, maxBudget = 15000) => {
    const res = await fetch(`${API_BASE_URL}/allocation/optimize`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        medicine_info: medicineInfo,
        max_inventory: maxInventory,
        max_budget: maxBudget
      })
    });
    return handleResponse<OptimizationResponse>(res);
  },

  runWhatIfScenario: async (medicineInfo: MedicineInfo, scenarioParams: { max_inventory: number; max_budget: number }) => {
    const res = await fetch(`${API_BASE_URL}/allocation/what-if`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        medicine_info: medicineInfo,
        scenario_params: scenarioParams
      })
    });
    return handleResponse<WhatIfResponse>(res);
  },

  logOutcome: async (payload: { allocation_id: string; medicine_id: string; hcp_id: string; actual_quantity: number; predicted_rx: number; actual_rx: number; predicted_roi: number }) => {
    const res = await fetch(`${API_BASE_URL}/outcomes`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    return handleResponse<any>(res);
  }
};
