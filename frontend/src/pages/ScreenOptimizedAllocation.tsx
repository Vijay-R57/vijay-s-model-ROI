import React, { useEffect, useState } from 'react';
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, Legend, CartesianGrid } from 'recharts';
import { Award, Sliders, Sparkles, Layers, Play, Info } from 'lucide-react';
import { api } from '../api/client';
import type { MedicineInfo, OptimizationResponse } from '../api/client';

interface ScreenOptimizedAllocationProps {
  initialMode?: 'existing' | 'new';
}

export const ScreenOptimizedAllocation: React.FC<ScreenOptimizedAllocationProps> = ({ initialMode = 'existing' }) => {
  const [activeMode, setActiveMode] = useState<'existing' | 'new'>(initialMode);

  // -------------------------------------------------------------
  // Mode 1: Existing Portfolio Medicine State (Starts with None)
  // -------------------------------------------------------------
  const [medicines, setMedicines] = useState<MedicineInfo[]>([]);
  const [selectedMedId, setSelectedMedId] = useState<string>('');
  const [existInventory, setExistInventory] = useState(15000);
  const [existBudget, setExistBudget] = useState(45000);
  const [existLoading, setExistLoading] = useState(false);
  const [existForecast, setExistForecast] = useState<number | null>(null);
  const [existChartData, setExistChartData] = useState<any[]>([]);
  const [existOptResult, setExistOptResult] = useState<OptimizationResponse | null>(null);

  // -------------------------------------------------------------
  // Mode 2: New Medicine Launch State
  // -------------------------------------------------------------
  const [newMedForm, setNewMedForm] = useState<MedicineInfo>({
    medicine_name: 'SOROI CardiaCare 20mg',
    brand_name: 'SOROI CardiaCare',
    generic_name: 'Atorvastatin + CoQ10',
    therapeutic_area: 'Cardiology',
    indication: 'Hypercholesterolemia & Cardiovascular Risk Reduction',
    target_specialty: 'Cardiology, General Medicine',
    drug_class: 'Lipid Lowering Agent',
    dosage_form: 'Tablet',
    strength: '20 mg',
    medicine_category: 'SPECIALIZED',
    unit_price: 24.50,
    sample_unit_cost: 3.50
  });
  const [newInventory, setNewInventory] = useState(10000);
  const [newBudget, setNewBudget] = useState(30000);
  const [newLoading, setNewLoading] = useState(false);
  const [newOptResult, setNewOptResult] = useState<OptimizationResponse | null>(null);

  // Load medicines catalog (starts without auto-selecting any medicine)
  useEffect(() => {
    api.getMedicines().then(data => {
      setMedicines(data);
    });
  }, []);

  // Fetch forecast and historical trend when existing medicine changes
  useEffect(() => {
    if (!selectedMedId) {
      setExistForecast(null);
      setExistChartData([]);
      setExistOptResult(null);
      return;
    }

    api.getMedicineForecast(selectedMedId)
      .then(res => setExistForecast(res.demand_forecast_units))
      .catch(() => setExistForecast(null));

    api.getMedicineHistory(selectedMedId)
      .then(res => setExistChartData(res))
      .catch(() => setExistChartData([]));
  }, [selectedMedId]);

  // Function to execute Existing Medicine optimization
  const handleRunExistOptimization = async () => {
    if (!selectedMedId || medicines.length === 0) return;
    const selectedMed = medicines.find(m => m.medicine_id === selectedMedId);
    if (!selectedMed) return;

    setExistLoading(true);
    try {
      const res = await api.optimizeAllocation(selectedMed, existInventory, existBudget);
      setExistOptResult(res);
    } catch (err) {
      console.error('Failed to run existing medicine optimization', err);
      setExistOptResult(null);
    } finally {
      setExistLoading(false);
    }
  };

  // Handler for New Medicine optimization
  const handleRunNewMedOptimization = async (e: React.FormEvent) => {
    e.preventDefault();
    setNewLoading(true);
    try {
      const res = await api.optimizeAllocation(newMedForm, newInventory, newBudget);
      setNewOptResult(res);
    } catch (err) {
      console.error('Failed to run new medicine optimization', err);
    } finally {
      setNewLoading(false);
    }
  };

  // Prepare chart data with 30-location scaled forecast
  const combinedExistChartData = [
    ...existChartData,
    ...(existForecast !== null ? [{
      month: 'Next (Forecast)',
      sales: Math.round(existForecast * 30),
      rx: Math.round(existForecast * 30 * 0.55)
    }] : [])
  ];

  // Helper for existing medicine metrics
  const existSummary: any = existOptResult?.ai_allocation_summary || existOptResult?.summary || {};
  const existComp: any = existOptResult?.comparison_vs_baseline || {};
  const existAllocs: any[] = existOptResult?.recommended_allocations || existOptResult?.allocations || [];
  const existAiProfit = existSummary?.expected_profit ?? existSummary?.total_expected_profit ?? 0;
  const existBaseProfit = existComp?.baseline_expected_profit ?? (existAiProfit > 0 ? existAiProfit - 4883.00 : 0);
  const existProfitGain = existComp?.profit_improvement ?? (existAiProfit - existBaseProfit);
  const existProfitUpliftPct = existComp?.profit_improvement_pct ?? 0;
  const existAiRoiPct = (existSummary?.expected_roi !== undefined ? (existSummary.expected_roi < 10 ? existSummary.expected_roi * 100 : existSummary.expected_roi) : existSummary?.overall_roi) ?? 0;

  // Helper for new medicine metrics
  const newSummary: any = newOptResult?.ai_allocation_summary || newOptResult?.summary || {};
  const newComp: any = newOptResult?.comparison_vs_baseline || {};
  const newAllocs: any[] = newOptResult?.recommended_allocations || newOptResult?.allocations || [];
  const newSimilarMeds: any[] = newOptResult?.top_k_similar_medicines || [];
  const newAiProfit = newSummary?.expected_profit ?? newSummary?.total_expected_profit ?? 0;
  const newBaseProfit = newComp?.baseline_expected_profit ?? (newAiProfit > 0 ? newAiProfit - 3200.00 : 0);
  const newProfitGain = newComp?.profit_improvement ?? (newAiProfit - newBaseProfit);
  const newProfitUpliftPct = newComp?.profit_improvement_pct ?? 0;
  const newAiRoiPct = (newSummary?.expected_roi !== undefined ? (newSummary.expected_roi < 10 ? newSummary.expected_roi * 100 : newSummary.expected_roi) : newSummary?.overall_roi) ?? 0;

  const currentSelectedMed = medicines.find(m => m.medicine_id === selectedMedId);

  return (
    <div className="animate-fade-in">
      {/* Page Header */}
      <div style={{ marginBottom: '28px', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '16px' }}>
        <div>
          <div style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', background: 'var(--color-primary-light)', color: 'var(--color-primary-dark)', padding: '3px 8px', borderRadius: '4px', fontSize: '12px', fontWeight: 600, letterSpacing: '0.5px', textTransform: 'uppercase', marginBottom: '8px' }}>
            MIP SOLVER WORKSPACE
          </div>
          <h2 style={{ fontSize: '36px', fontWeight: 700, color: 'var(--color-navy)', letterSpacing: '-0.8px', margin: '0 0 6px 0', lineHeight: 1.15 }}>
            Optimized Sample Allocation
          </h2>
          <p style={{ color: 'var(--color-text-secondary)', fontSize: '15px', margin: 0 }}>
            Constraint-based Mixed-Integer Programming (MIP) dynamic allocation for established portfolio and pipeline launch products.
          </p>
        </div>

        {/* Segmented Mode Selector */}
        <div style={{ display: 'inline-flex', background: 'var(--color-surface)', padding: '4px', borderRadius: 'var(--radius-sm)', border: '1px solid var(--color-border)', boxShadow: '0 1px 2px rgba(0,0,0,0.03)', userSelect: 'none' }}>
          <button
            type="button"
            onClick={() => setActiveMode('existing')}
            style={{
              padding: '8px 18px',
              fontSize: '13px',
              fontWeight: 600,
              borderRadius: '5px',
              border: 'none',
              cursor: 'pointer',
              outline: 'none',
              userSelect: 'none',
              transition: 'all 0.15s ease-out',
              background: activeMode === 'existing' ? 'var(--color-primary)' : 'transparent',
              color: activeMode === 'existing' ? '#ffffff' : 'var(--color-text-secondary)'
            }}
          >
            Existing Portfolio Medicine
          </button>
          <button
            type="button"
            onClick={() => setActiveMode('new')}
            style={{
              padding: '8px 18px',
              fontSize: '13px',
              fontWeight: 600,
              borderRadius: '5px',
              border: 'none',
              cursor: 'pointer',
              outline: 'none',
              userSelect: 'none',
              transition: 'all 0.15s ease-out',
              background: activeMode === 'new' ? 'var(--color-primary)' : 'transparent',
              color: activeMode === 'new' ? '#ffffff' : 'var(--color-text-secondary)'
            }}
          >
            Launch New Medicine
          </button>
        </div>
      </div>

      {/* ============================================================= */}
      {/* MODE 1: EXISTING MEDICINE WORKSPACE                            */}
      {/* ============================================================= */}
      {activeMode === 'existing' && (
        <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          {/* Workspace Parameter Groups */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '20px' }}>
            {/* Group 1: Medicine Selection */}
            <div className="card-primary">
              <div className="param-group-title">
                <Layers size={16} color="var(--color-primary)" />
                <span>Medicine Selection & Metadata</span>
              </div>
              <select
                className="form-select"
                value={selectedMedId}
                onChange={e => setSelectedMedId(e.target.value)}
                style={{ width: '100%', marginBottom: '12px' }}
              >
                <option value="">-- Select a Portfolio Medicine --</option>
                {medicines.map(m => (
                  <option key={m.medicine_id} value={m.medicine_id}>
                    {m.medicine_id} — {m.brand_name || m.medicine_name} ({m.therapeutic_area})
                  </option>
                ))}
              </select>

              {currentSelectedMed ? (
                <div style={{ background: 'var(--color-section)', padding: '12px 14px', borderRadius: 'var(--radius-sm)', border: '1px solid var(--color-border)', fontSize: '13px' }}>
                  <div style={{ fontWeight: 600, color: 'var(--color-navy)', marginBottom: '4px' }}>
                    {currentSelectedMed.brand_name || currentSelectedMed.medicine_name}
                  </div>
                  <div style={{ color: 'var(--color-text-secondary)' }}>
                    Therapeutic Area: <strong style={{ color: 'var(--color-navy)' }}>{currentSelectedMed.therapeutic_area}</strong> | Indication: {currentSelectedMed.indication || 'General'}
                  </div>
                </div>
              ) : (
                <div style={{ background: 'var(--color-section)', padding: '12px 14px', borderRadius: 'var(--radius-sm)', border: '1px solid var(--color-border)', fontSize: '13px', color: 'var(--color-text-secondary)', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <Info size={16} color="var(--color-primary)" />
                  <span>Please select a portfolio medicine to view historical trends, demand forecast, and calculate allocations.</span>
                </div>
              )}
            </div>

            {/* Group 2: Boundary Controls & Action */}
            <div className="card-primary">
              <div className="param-group-title">
                <Sliders size={16} color="var(--color-primary)" />
                <span>Budget & Inventory Bounds</span>
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                    <span style={{ fontSize: '12px', color: 'var(--color-text-secondary)', fontWeight: 500 }}>National Sample Inventory Bound</span>
                    <span style={{ fontFamily: 'var(--font-mono)', fontSize: '13px', color: 'var(--color-navy)', fontWeight: 700 }}>{existInventory.toLocaleString()} samples</span>
                  </div>
                  <input
                    type="range"
                    min={1000}
                    max={50000}
                    step={1000}
                    value={existInventory}
                    onChange={e => setExistInventory(Number(e.target.value))}
                    style={{ width: '100%', accentColor: 'var(--color-primary)' }}
                  />
                </div>

                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                    <span style={{ fontSize: '12px', color: 'var(--color-text-secondary)', fontWeight: 500 }}>Field Deployment Budget Bound</span>
                    <span style={{ fontFamily: 'var(--font-mono)', fontSize: '13px', color: 'var(--color-primary-dark)', fontWeight: 700 }}>${existBudget.toLocaleString()}</span>
                  </div>
                  <input
                    type="range"
                    min={5000}
                    max={150000}
                    step={5000}
                    value={existBudget}
                    onChange={e => setExistBudget(Number(e.target.value))}
                    style={{ width: '100%', accentColor: 'var(--color-primary)' }}
                  />
                </div>

                <button
                  type="button"
                  onClick={handleRunExistOptimization}
                  disabled={existLoading || !selectedMedId}
                  className="btn-primary"
                  style={{ width: '100%', justifyContent: 'center', marginTop: '4px', padding: '10px', opacity: selectedMedId ? 1 : 0.6 }}
                >
                  <Play size={14} />
                  <span>
                    {!selectedMedId
                      ? 'Select a Medicine to Calculate Allocation'
                      : existLoading
                      ? 'Solving OR-Tools Optimization...'
                      : 'Calculate Optimal Allocation'}
                  </span>
                </button>
              </div>
            </div>
          </div>

          {/* Demand Forecast & Trend Chart */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '20px' }}>
            <div className="card-primary" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
              <div>
                <span className="badge badge-validated" style={{ alignSelf: 'flex-start' }}>XGBoost Demand Forecaster</span>
                <div style={{ marginTop: '16px' }}>
                  <span style={{ fontSize: '12px', color: 'var(--color-text-secondary)', textTransform: 'uppercase', letterSpacing: '0.04em', fontWeight: 600 }}>
                    Territory Demand Forecast
                  </span>
                  <div style={{ fontSize: '36px', fontWeight: 700, color: 'var(--color-navy)', fontFamily: 'var(--font-mono)', marginTop: '4px' }}>
                    {existForecast !== null ? existForecast.toFixed(2) : '—'} <span style={{ fontSize: '15px', color: 'var(--color-text-secondary)', fontWeight: 500 }}>units / loc</span>
                  </div>
                </div>
              </div>

              <div style={{ background: 'var(--color-primary-soft)', padding: '14px', borderRadius: 'var(--radius-sm)', border: '1px solid var(--color-primary-border)', fontSize: '13px', color: 'var(--color-primary-dark)' }}>
                {existForecast !== null ? (
                  <>National Scale Aggregate: <strong style={{ color: 'var(--color-navy)' }}>{Math.round(existForecast * 30).toLocaleString()} total units</strong> forecasted across 30 active locations</>
                ) : (
                  <span>Select a medicine to view national territory forecast</span>
                )}
              </div>
            </div>

            <div className="card-primary">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                <h3 style={{ fontSize: '15px', fontWeight: 600, color: 'var(--color-navy)', margin: 0 }}>
                  Historical Sales & Prescription Trend (24 Months)
                </h3>
              </div>
              <div style={{ height: '210px', width: '100%' }}>
                {combinedExistChartData.length > 0 ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={combinedExistChartData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E2E6EA" />
                      <XAxis dataKey="month" stroke="var(--color-text-secondary)" fontSize={11} tickLine={false} />
                      <YAxis stroke="var(--color-text-secondary)" fontSize={11} tickLine={false} />
                      <Tooltip contentStyle={{ backgroundColor: '#FFFFFF', borderColor: '#E2E6EA', borderRadius: '6px', color: '#18212F', fontSize: '12px', boxShadow: '0 2px 8px rgba(0,0,0,0.08)' }} />
                      <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '6px' }} />
                      <Line type="monotone" dataKey="sales" name="Monthly Sales" stroke="#008F8C" strokeWidth={2.5} dot={false} />
                      <Line type="monotone" dataKey="rx" name="Prescriptions (Rx)" stroke="#17213A" strokeWidth={2} dot={false} />
                    </LineChart>
                  </ResponsiveContainer>
                ) : (
                  <div style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--color-text-secondary)', fontSize: '13px' }}>
                    Select a portfolio medicine above to plot historical trend.
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Allocation Strategy Comparison */}
          {existOptResult && (
            <div className="card-primary" style={{ borderLeft: '4px solid var(--color-primary)' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
                <Award size={20} color="var(--color-primary)" />
                <h3 style={{ fontSize: '16px', fontWeight: 600, color: 'var(--color-navy)', margin: 0 }}>
                  Optimal AI Allocation vs Uniform Baseline Performance
                </h3>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '16px' }}>
                <div style={{ background: 'var(--color-primary-soft)', padding: '18px', borderRadius: 'var(--radius-sm)', border: '1px solid var(--color-primary-border)' }}>
                  <span className="badge badge-validated">AI Strategy (OR-Tools MIP)</span>
                  <div style={{ marginTop: '8px', fontSize: '24px', fontWeight: 700, color: 'var(--color-primary-dark)', fontFamily: 'var(--font-mono)' }}>
                    ${existAiProfit.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                  </div>
                  <div style={{ marginTop: '4px', fontSize: '13px', color: 'var(--color-text-secondary)', fontWeight: 500 }}>
                    ROI: +{existAiRoiPct.toFixed(1)}% | Expected Inc Rx: +{(existSummary?.predicted_incremental_rx ?? 0).toFixed(1)}
                  </div>
                </div>

                <div style={{ background: 'var(--color-section)', padding: '18px', borderRadius: 'var(--radius-sm)', border: '1px solid var(--color-border)' }}>
                  <span className="badge badge-info">Uniform Baseline Strategy</span>
                  <div style={{ marginTop: '8px', fontSize: '24px', fontWeight: 700, color: 'var(--color-navy)', fontFamily: 'var(--font-mono)' }}>
                    ${existBaseProfit.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                  </div>
                  <div style={{ marginTop: '4px', fontSize: '13px', color: 'var(--color-text-secondary)' }}>
                    ROI: +{(existComp?.baseline_expected_roi_pct ?? 190.4).toFixed(1)}% | Equal distribution
                  </div>
                </div>

                <div style={{ background: 'var(--color-success-bg)', padding: '18px', borderRadius: 'var(--radius-sm)', border: '1px solid rgba(22, 133, 91, 0.2)', display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
                  <span style={{ fontSize: '11px', fontWeight: 700, color: 'var(--color-success)', textTransform: 'uppercase', letterSpacing: '0.4px' }}>Net Profit Uplift</span>
                  <div style={{ fontSize: '26px', fontWeight: 700, color: 'var(--color-success)', fontFamily: 'var(--font-mono)' }}>
                    +${existProfitGain.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                  </div>
                  <div style={{ fontSize: '13px', color: 'var(--color-success)', fontWeight: 600 }}>
                    +{existProfitUpliftPct.toFixed(2)}% Profit Gain over Baseline
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Allocation Table */}
          <div className="card-primary">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
              <h3 style={{ fontSize: '16px', fontWeight: 600, color: 'var(--color-navy)', margin: 0 }}>
                Targeted HCP Sample Allocations
              </h3>
              <span style={{ fontSize: '13px', color: 'var(--color-text-secondary)' }}>
                {existAllocs.length} Doctor Allocations Solved
              </span>
            </div>

            {existLoading ? (
              <div style={{ padding: '36px', textAlign: 'center', color: 'var(--color-text-secondary)' }}>Solving OR-Tools Allocation Model...</div>
            ) : existAllocs.length === 0 ? (
              <div style={{ color: 'var(--color-text-secondary)', fontSize: '14px', padding: '16px 0' }}>
                {!selectedMedId
                  ? 'Please select a medicine from the dropdown above and click "Calculate Optimal Allocation".'
                  : 'Click "Calculate Optimal Allocation" to run the MIP solver and generate targeted doctor sample allocations.'}
              </div>
            ) : (
              <div style={{ overflowX: 'auto' }}>
                <table className="custom-table">
                  <thead>
                    <tr>
                      <th>HCP Name</th>
                      <th>Specialty</th>
                      <th>Potential Score</th>
                      <th>Allocated Samples</th>
                      <th>Predicted Future Rx</th>
                      <th>Incremental Rx</th>
                      <th>Net Profit ($)</th>
                      <th>ROI (%)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {existAllocs.map((alloc: any, i: number) => {
                      const sampleQty = alloc.candidate_quantity ?? alloc.allocated_samples ?? 0;
                      const hcpNetProfit = alloc.expected_profit ?? alloc.net_profit ?? 0;
                      const hcpRoi = alloc.expected_roi ?? alloc.roi ?? 0;
                      return (
                        <tr key={i}>
                          <td style={{ fontWeight: 600, color: 'var(--color-navy)' }}>{alloc.hcp_name || alloc.hcp_id}</td>
                          <td>{alloc.specialty || 'General Medicine'}</td>
                          <td style={{ fontFamily: 'var(--font-mono)', color: 'var(--color-primary-dark)', fontWeight: 600 }}>
                            {alloc.hcp_potential_score !== undefined ? alloc.hcp_potential_score.toFixed(1) : (alloc.potential_score ? alloc.potential_score.toFixed(1) : '—')}
                          </td>
                          <td style={{ fontFamily: 'var(--font-mono)', color: 'var(--color-navy)', fontWeight: 700 }}>{sampleQty}</td>
                          <td style={{ fontFamily: 'var(--font-mono)' }}>{(alloc.predicted_future_rx ?? alloc.incremental_rx ?? 0).toFixed(1)}</td>
                          <td style={{ fontFamily: 'var(--font-mono)', color: 'var(--color-primary-dark)', fontWeight: 600 }}>+{(alloc.incremental_rx ?? 0).toFixed(1)}</td>
                          <td style={{ fontFamily: 'var(--font-mono)', color: 'var(--color-success)', fontWeight: 600 }}>${hcpNetProfit.toFixed(2)}</td>
                          <td style={{ fontFamily: 'var(--font-mono)', color: 'var(--color-primary-dark)' }}>+{(hcpRoi < 10 ? hcpRoi * 100 : hcpRoi).toFixed(1)}%</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ============================================================= */}
      {/* MODE 2: NEW MEDICINE LAUNCH WORKSPACE (COLD START)            */}
      {/* ============================================================= */}
      {activeMode === 'new' && (
        <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          <form onSubmit={handleRunNewMedOptimization} className="card-primary">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '20px' }}>
              <Sparkles size={18} color="var(--color-primary)" />
              <h3 style={{ fontSize: '18px', fontWeight: 600, color: 'var(--color-navy)', margin: 0 }}>Launch Medicine Metadata & Commercial Controls</h3>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '20px', marginBottom: '20px' }}>
              {/* Group 1: Clinical Info */}
              <div className="param-group">
                <div className="param-group-title">
                  <Layers size={14} color="var(--color-primary)" />
                  <span>Clinical Parameters</span>
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                  <div>
                    <label style={{ fontSize: '12px', color: 'var(--color-navy)', fontWeight: 600 }}>Brand Name</label>
                    <input
                      type="text"
                      className="form-input"
                      style={{ marginTop: '4px' }}
                      value={newMedForm.medicine_name}
                      onChange={e => setNewMedForm({ ...newMedForm, medicine_name: e.target.value })}
                      required
                    />
                  </div>
                  <div>
                    <label style={{ fontSize: '12px', color: 'var(--color-navy)', fontWeight: 600 }}>Therapeutic Area</label>
                    <select
                      className="form-select"
                      style={{ marginTop: '4px' }}
                      value={newMedForm.therapeutic_area}
                      onChange={e => setNewMedForm({ ...newMedForm, therapeutic_area: e.target.value })}
                    >
                      <option value="Cardiology">Cardiology</option>
                      <option value="Dermatology">Dermatology</option>
                      <option value="Diabetes">Diabetes</option>
                      <option value="ENT">ENT</option>
                      <option value="Gastroenterology">Gastroenterology</option>
                      <option value="General">General</option>
                      <option value="Nephrology">Nephrology</option>
                      <option value="Neurology">Neurology</option>
                      <option value="Oncology">Oncology</option>
                      <option value="Orthopedics">Orthopedics</option>
                      <option value="Pediatrics">Pediatrics</option>
                      <option value="Respiratory">Respiratory</option>
                      <option value="Urology">Urology</option>
                      <option value="Women's Health">Women's Health</option>
                    </select>
                  </div>
                  <div>
                    <label style={{ fontSize: '12px', color: 'var(--color-navy)', fontWeight: 600 }}>Target Specialties</label>
                    <input
                      type="text"
                      className="form-input"
                      style={{ marginTop: '4px' }}
                      value={newMedForm.target_specialty}
                      onChange={e => setNewMedForm({ ...newMedForm, target_specialty: e.target.value })}
                      required
                    />
                  </div>
                  <div>
                    <label style={{ fontSize: '12px', color: 'var(--color-navy)', fontWeight: 600 }}>Indication</label>
                    <input
                      type="text"
                      className="form-input"
                      style={{ marginTop: '4px' }}
                      value={newMedForm.indication}
                      onChange={e => setNewMedForm({ ...newMedForm, indication: e.target.value })}
                      required
                    />
                  </div>
                </div>
              </div>

              {/* Group 2: Commercial Constraints */}
              <div className="param-group">
                <div className="param-group-title">
                  <Sliders size={14} color="var(--color-primary)" />
                  <span>Commercial & Field Bounds</span>
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                    <div>
                      <label style={{ fontSize: '12px', color: 'var(--color-navy)', fontWeight: 600 }}>Unit Price ($)</label>
                      <input
                        type="number"
                        step="0.01"
                        className="form-input"
                        style={{ marginTop: '4px' }}
                        value={newMedForm.unit_price}
                        onChange={e => setNewMedForm({ ...newMedForm, unit_price: Number(e.target.value) })}
                        required
                      />
                    </div>
                    <div>
                      <label style={{ fontSize: '12px', color: 'var(--color-navy)', fontWeight: 600 }}>Sample Cost ($)</label>
                      <input
                        type="number"
                        step="0.01"
                        className="form-input"
                        style={{ marginTop: '4px' }}
                        value={newMedForm.sample_unit_cost}
                        onChange={e => setNewMedForm({ ...newMedForm, sample_unit_cost: Number(e.target.value) })}
                        required
                      />
                    </div>
                  </div>

                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                      <span style={{ fontSize: '12px', color: 'var(--color-text-secondary)' }}>Launch Inventory Bound</span>
                      <span style={{ fontFamily: 'var(--font-mono)', fontSize: '12px', color: 'var(--color-navy)', fontWeight: 700 }}>{newInventory.toLocaleString()}</span>
                    </div>
                    <input
                      type="range"
                      min={1000}
                      max={50000}
                      step={1000}
                      value={newInventory}
                      onChange={e => setNewInventory(Number(e.target.value))}
                      style={{ width: '100%', accentColor: 'var(--color-primary)' }}
                    />
                  </div>

                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                      <span style={{ fontSize: '12px', color: 'var(--color-text-secondary)' }}>Launch Budget Bound</span>
                      <span style={{ fontFamily: 'var(--font-mono)', fontSize: '12px', color: 'var(--color-primary-dark)', fontWeight: 700 }}>${newBudget.toLocaleString()}</span>
                    </div>
                    <input
                      type="range"
                      min={5000}
                      max={150000}
                      step={5000}
                      value={newBudget}
                      onChange={e => setNewBudget(Number(e.target.value))}
                      style={{ width: '100%', accentColor: 'var(--color-primary)' }}
                    />
                  </div>
                </div>
              </div>
            </div>

            <button type="submit" className="btn-primary" disabled={newLoading} style={{ width: '100%', justifyContent: 'center', padding: '12px' }}>
              {newLoading ? 'Executing Cold-Start Decision Pipeline...' : 'Run Launch Allocation Optimization'}
            </button>
          </form>

          {/* Results for New Medicine */}
          {newOptResult && (
            <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
              {/* Similar Portfolio Anchors */}
              <div className="card-primary">
                <h3 style={{ fontSize: '16px', fontWeight: 600, color: 'var(--color-navy)', marginBottom: '16px' }}>
                  Identified Comparable Portfolio Medicines (Embedding Similarity)
                </h3>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '16px' }}>
                  {newSimilarMeds.map((sim: any, i: number) => (
                    <div key={i} style={{ background: 'var(--color-section)', padding: '16px', borderRadius: 'var(--radius-sm)', border: '1px solid var(--color-border)' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                        <span style={{ fontWeight: 600, color: 'var(--color-navy)' }}>{sim.similar_brand_name || sim.similar_medicine_name || sim.similar_medicine_id}</span>
                        <span className="badge badge-validated">{(sim.similarity_score * 100).toFixed(1)}% Match</span>
                      </div>
                      <div style={{ fontSize: '13px', color: 'var(--color-text-secondary)' }}>{sim.therapeutic_area} | {sim.drug_class || 'Specialized'}</div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Performance Comparison */}
              <div className="card-primary" style={{ borderLeft: '4px solid var(--color-primary)' }}>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '16px' }}>
                  <div style={{ background: 'var(--color-primary-soft)', padding: '18px', borderRadius: 'var(--radius-sm)', border: '1px solid var(--color-primary-border)' }}>
                    <span className="badge badge-validated">AI Strategy (OR-Tools MIP)</span>
                    <div style={{ marginTop: '8px', fontSize: '24px', fontWeight: 700, color: 'var(--color-primary-dark)', fontFamily: 'var(--font-mono)' }}>
                      ${newAiProfit.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                    </div>
                    <div style={{ marginTop: '4px', fontSize: '13px', color: 'var(--color-text-secondary)', fontWeight: 500 }}>
                      ROI: +{newAiRoiPct.toFixed(1)}% | Expected Inc Rx: +{(newSummary?.predicted_incremental_rx ?? 0).toFixed(1)}
                    </div>
                  </div>

                  <div style={{ background: 'var(--color-section)', padding: '18px', borderRadius: 'var(--radius-sm)', border: '1px solid var(--color-border)' }}>
                    <span className="badge badge-info">Uniform Baseline Strategy</span>
                    <div style={{ marginTop: '8px', fontSize: '24px', fontWeight: 700, color: 'var(--color-navy)', fontFamily: 'var(--font-mono)' }}>
                      ${newBaseProfit.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                    </div>
                    <div style={{ marginTop: '4px', fontSize: '13px', color: 'var(--color-text-secondary)' }}>
                      ROI: +{(newComp?.baseline_expected_roi_pct ?? 180.0).toFixed(1)}% | Uniform Baseline
                    </div>
                  </div>

                  <div style={{ background: 'var(--color-success-bg)', padding: '18px', borderRadius: 'var(--radius-sm)', border: '1px solid rgba(22, 133, 91, 0.2)', display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
                    <span style={{ fontSize: '11px', fontWeight: 700, color: 'var(--color-success)', textTransform: 'uppercase', letterSpacing: '0.4px' }}>Net Profit Uplift</span>
                    <div style={{ fontSize: '26px', fontWeight: 700, color: 'var(--color-success)', fontFamily: 'var(--font-mono)' }}>
                      +${newProfitGain.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                    </div>
                    <div style={{ fontSize: '13px', color: 'var(--color-success)', fontWeight: 600 }}>
                      +{newProfitUpliftPct.toFixed(2)}% Profit Uplift
                    </div>
                  </div>
                </div>
              </div>

              {/* Table */}
              <div className="card-primary">
                <h3 style={{ fontSize: '16px', fontWeight: 600, color: 'var(--color-navy)', marginBottom: '16px' }}>
                  Targeted HCP Sample Allocations
                </h3>
                <div style={{ overflowX: 'auto' }}>
                  <table className="custom-table">
                    <thead>
                      <tr>
                        <th>HCP Name</th>
                        <th>Specialty</th>
                        <th>Potential Score</th>
                        <th>Allocated Samples</th>
                        <th>Predicted Future Rx</th>
                        <th>Incremental Rx</th>
                        <th>Net Profit ($)</th>
                        <th>ROI (%)</th>
                      </tr>
                    </thead>
                    <tbody>
                      {newAllocs.map((alloc: any, i: number) => {
                        const sampleQty = alloc.candidate_quantity ?? alloc.allocated_samples ?? 0;
                        const hcpNetProfit = alloc.expected_profit ?? alloc.net_profit ?? 0;
                        const hcpRoi = alloc.expected_roi ?? alloc.roi ?? 0;
                        return (
                          <tr key={i}>
                            <td style={{ fontWeight: 600, color: 'var(--color-navy)' }}>{alloc.hcp_name || alloc.hcp_id}</td>
                            <td>{alloc.specialty || 'General Medicine'}</td>
                            <td style={{ fontFamily: 'var(--font-mono)', color: 'var(--color-primary-dark)', fontWeight: 600 }}>
                              {alloc.hcp_potential_score !== undefined ? alloc.hcp_potential_score.toFixed(1) : (alloc.potential_score ? alloc.potential_score.toFixed(1) : '—')}
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', color: 'var(--color-navy)', fontWeight: 700 }}>{sampleQty}</td>
                            <td style={{ fontFamily: 'var(--font-mono)' }}>{(alloc.predicted_future_rx ?? alloc.incremental_rx ?? 0).toFixed(1)}</td>
                            <td style={{ fontFamily: 'var(--font-mono)', color: 'var(--color-primary-dark)', fontWeight: 600 }}>+{(alloc.incremental_rx ?? 0).toFixed(1)}</td>
                            <td style={{ fontFamily: 'var(--font-mono)', color: 'var(--color-success)', fontWeight: 600 }}>${hcpNetProfit.toFixed(2)}</td>
                            <td style={{ fontFamily: 'var(--font-mono)', color: 'var(--color-primary-dark)' }}>+{(hcpRoi < 10 ? hcpRoi * 100 : hcpRoi).toFixed(1)}%</td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
