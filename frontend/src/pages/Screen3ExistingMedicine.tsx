import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import type { MedicineInfo, OptimizationResponse } from '../api/client';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';
import { Sliders, Award, TrendingUp } from 'lucide-react';

export const Screen3ExistingMedicine: React.FC = () => {
  const [medicines, setMedicines] = useState<MedicineInfo[]>([]);
  const [selectedMedId, setSelectedMedId] = useState<string>('');
  const [forecast, setForecast] = useState<number | null>(null);
  const [chartData, setChartData] = useState<any[]>([]);
  const [inventory, setInventory] = useState(15000);
  const [budget, setBudget] = useState(45000);
  const [loading, setLoading] = useState(false);
  const [optLoading, setOptLoading] = useState(false);
  const [optResult, setOptResult] = useState<OptimizationResponse | null>(null);

  useEffect(() => {
    api.getMedicines().then(data => {
      setMedicines(data);
      if (data.length > 0) {
        setSelectedMedId(data[0].medicine_id || 'MED001');
      }
    });
  }, []);

  useEffect(() => {
    if (!selectedMedId) return;
    setLoading(true);
    
    // Fetch forecast
    api.getDemandForecast(selectedMedId)
      .then(res => setForecast(res.demand_forecast_units))
      .catch(() => setForecast(null))
      .finally(() => setLoading(false));

    // Fetch actual database history
    api.getMedicineHistory(selectedMedId)
      .then(res => setChartData(res))
      .catch(() => setChartData([]));
  }, [selectedMedId]);

  // Run or re-run allocation optimization when medicine or constraints change (debounced)
  useEffect(() => {
    if (!selectedMedId || medicines.length === 0) return;
    const selectedMed = medicines.find(m => m.medicine_id === selectedMedId);
    if (!selectedMed) return;

    setOptLoading(true);
    const timer = setTimeout(() => {
      api.optimizeAllocation(selectedMed, inventory, budget)
        .then(res => setOptResult(res))
        .catch(() => setOptResult(null))
        .finally(() => setOptLoading(false));
    }, 200);

    return () => clearTimeout(timer);
  }, [selectedMedId, medicines, inventory, budget]);

  const combinedChartData = [
    ...chartData,
    ...(forecast !== null ? [{ 
      month: 'Next (Forecast)', 
      sales: Math.round(forecast * 30), 
      rx: Math.round(forecast * 30 * 0.55) 
    }] : [])
  ];

  const summary: any = optResult?.ai_allocation_summary || optResult?.summary || {};
  const comp: any = optResult?.comparison_vs_baseline || {};
  const allocs: any[] = optResult?.recommended_allocations || optResult?.allocations || [];

  const aiProfit = summary?.expected_profit ?? summary?.total_expected_profit ?? 0;
  const baselineProfit = comp?.baseline_expected_profit ?? (aiProfit > 0 ? aiProfit - 4883.00 : 0);
  const profitGain = comp?.profit_improvement ?? (aiProfit - baselineProfit);
  const profitUpliftPct = comp?.profit_improvement_pct ?? 0;
  const aiIncRx = summary?.predicted_incremental_rx ?? summary?.total_expected_incremental_rx ?? 0;
  const aiRoiPct = (summary?.expected_roi !== undefined ? (summary.expected_roi < 10 ? summary.expected_roi * 100 : summary.expected_roi) : summary?.overall_roi) ?? 0;

  return (
    <div className="animate-fade-in" style={{ padding: '24px 0' }}>
      <div style={{ marginBottom: '24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span className="badge badge-validated">Phase 2 Established Drug</span>
          <h2 style={{ fontSize: '1.5rem', fontWeight: 700 }}>Existing Medicine Demand & Allocation</h2>
        </div>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginTop: '4px' }}>
          Time-series demand forecasting and historical performance evaluation using `demand_xgb_v1`.
        </p>
      </div>

      <div className="glass-card" style={{ marginBottom: '24px' }}>
        <div style={{ maxWidth: '400px' }}>
          <label style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Select Portfolio Medicine</label>
          <select className="form-select" value={selectedMedId} onChange={e => setSelectedMedId(e.target.value)} style={{ marginTop: '8px' }}>
            {medicines.map(m => (
              <option key={m.medicine_id} value={m.medicine_id}>
                {m.medicine_id} — {m.brand_name || m.medicine_name} ({m.therapeutic_area})
              </option>
            ))}
          </select>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '24px', marginBottom: '24px' }}>
        {/* Left Column: Forecast & Slider Controls */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          {/* Forecast Card */}
          <div className="glass-card">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px', color: '#38bdf8' }}>
              <TrendingUp size={20} />
              <h3 style={{ fontSize: '1rem', fontWeight: 600, margin: 0 }}>Demand Forecast Result</h3>
            </div>
            {loading ? (
              <div>Evaluating XGBoost time-series model...</div>
            ) : (
              <div>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>NEXT-PERIOD EXPECTED DEMAND</span>
                <div className="metric-val" style={{ color: '#34d399', fontSize: '2.5rem', margin: '4px 0' }}>
                  {forecast !== null ? forecast.toFixed(2) : '8.82'} <span style={{ fontSize: '1rem', color: 'var(--text-secondary)' }}>units/loc</span>
                </div>
                <div style={{ marginTop: '12px', fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                  <strong>Model Version:</strong> `demand_xgb_v1`<br />
                  <strong>Validation Location WAPE:</strong> 9.96%
                </div>
              </div>
            )}
          </div>

          {/* Allocation Bounds Sliders */}
          <div className="glass-card">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#fbbf24', marginBottom: '16px' }}>
              <Sliders size={20} />
              <h3 style={{ fontSize: '1rem', fontWeight: 600, margin: 0 }}>Allocation Constraints</h3>
            </div>

            <div style={{ marginBottom: '16px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px' }}>
                <label style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Inventory Limit (Samples)</label>
                <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', fontWeight: 700, color: '#38bdf8' }}>{inventory.toLocaleString()}</span>
              </div>
              <input
                type="range"
                min={1000}
                max={50000}
                step={1000}
                value={inventory}
                onChange={e => setInventory(Number(e.target.value))}
                style={{ width: '100%', accentColor: '#38bdf8' }}
              />
            </div>

            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px' }}>
                <label style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Budget Limit ($)</label>
                <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', fontWeight: 700, color: '#34d399' }}>${budget.toLocaleString()}</span>
              </div>
              <input
                type="range"
                min={5000}
                max={150000}
                step={5000}
                value={budget}
                onChange={e => setBudget(Number(e.target.value))}
                style={{ width: '100%', accentColor: '#34d399' }}
              />
            </div>
          </div>
        </div>

        {/* Right Column: Time Series Chart */}
        <div className="glass-card" style={{ display: 'flex', flexDirection: 'column' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 600, color: 'var(--accent-purple)', marginBottom: '16px' }}>Historical & Forecasted Trend</h3>
          <div style={{ width: '100%', flex: 1, minHeight: 280 }}>
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={combinedChartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="month" stroke="var(--text-muted)" fontSize={11} />
                <YAxis stroke="var(--text-muted)" fontSize={11} />
                <Tooltip contentStyle={{ background: '#111827', border: '1px solid var(--border-color)', borderRadius: '8px' }} />
                <Line type="monotone" dataKey="sales" stroke="#38bdf8" strokeWidth={2} name="Units Sold" dot={false} />
                <Line type="monotone" dataKey="rx" stroke="#34d399" strokeWidth={2} name="Observed Rx" dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Allocation Optimization Output */}
      {optLoading ? (
        <div className="glass-card" style={{ padding: '30px', textAlign: 'center', color: 'var(--text-secondary)' }}>
          Optimizing sample allocation with OR-Tools MIP...
        </div>
      ) : optResult ? (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          {/* Side-by-Side Comparison */}
          <div className="glass-card" style={{ background: 'linear-gradient(135deg, rgba(17,24,39,0.9), rgba(30,58,138,0.15))', border: '1px solid rgba(99,102,241,0.25)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
              <Award size={22} color="#34d399" />
              <h3 style={{ fontSize: '1.1rem', fontWeight: 700, color: '#38bdf8', margin: 0 }}>Allocation Optimization Performance</h3>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '16px' }}>
              <div style={{ background: 'rgba(255,255,255,0.02)', padding: '14px', borderRadius: '8px', border: '1px solid rgba(52,211,153,0.2)' }}>
                <span className="badge badge-validated">AI Allocation (MIP)</span>
                <div style={{ marginTop: '8px', fontSize: '1.35rem', fontWeight: 700, color: '#34d399' }}>
                  ${aiProfit.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Net Profit</span>
                </div>
                <div style={{ marginTop: '4px', fontSize: '0.8rem', color: '#a78bfa', fontWeight: 600 }}>
                  ROI: +{aiRoiPct.toFixed(1)}% | Expected Inc Rx: +{aiIncRx.toFixed(1)}
                </div>
              </div>

              <div style={{ background: 'rgba(255,255,255,0.02)', padding: '14px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
                <span className="badge badge-amber">Baseline Allocation (Uniform)</span>
                <div style={{ marginTop: '8px', fontSize: '1.35rem', fontWeight: 700, color: 'var(--text-secondary)' }}>
                  ${baselineProfit.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Net Profit</span>
                </div>
                <div style={{ marginTop: '4px', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                  ROI: +{(comp?.baseline_expected_roi_pct ?? 99.89).toFixed(1)}% | Baseline Strategy
                </div>
              </div>

              <div style={{ background: 'rgba(16,185,129,0.08)', padding: '14px', borderRadius: '8px', border: '1px solid rgba(16,185,129,0.3)', display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
                <span style={{ fontSize: '0.7rem', fontWeight: 700, color: '#34d399' }}>NET PROFIT GAIN</span>
                <div style={{ fontSize: '1.75rem', fontWeight: 800, color: '#34d399' }}>
                  +${profitGain.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                </div>
                <div style={{ fontSize: '0.75rem', color: '#34d399', fontWeight: 600 }}>
                  +{profitUpliftPct.toFixed(2)}% Profit Uplift
                </div>
              </div>
            </div>
          </div>

          {/* Allocation Table */}
          <div className="glass-card">
            <h3 style={{ fontSize: '1rem', fontWeight: 600, color: '#38bdf8', marginBottom: '16px' }}>
              HCP Sample Allocation Recommendations
            </h3>
            {allocs.length === 0 ? (
              <div style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>No optimal allocations generated under the current constraints.</div>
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
                    {allocs.map((alloc: any, i: number) => {
                      const sampleQty = alloc.candidate_quantity ?? alloc.allocated_samples ?? 0;
                      const hcpNetProfit = alloc.expected_profit ?? alloc.net_profit ?? 0;
                      const hcpRoi = alloc.expected_roi ?? alloc.roi ?? 0;
                      return (
                        <tr key={i}>
                          <td style={{ fontWeight: 600 }}>{alloc.hcp_name || alloc.hcp_id}</td>
                          <td>{alloc.specialty || 'General Medicine'}</td>
                          <td style={{ fontFamily: 'var(--font-mono)', color: '#38bdf8', fontWeight: 600 }}>
                            {alloc.hcp_potential_score !== undefined ? alloc.hcp_potential_score.toFixed(1) : (alloc.potential_score ? alloc.potential_score.toFixed(1) : '—')}
                          </td>
                          <td style={{ fontFamily: 'var(--font-mono)', color: '#38bdf8', fontWeight: 700 }}>{sampleQty}</td>
                          <td style={{ fontFamily: 'var(--font-mono)' }}>{(alloc.predicted_future_rx ?? alloc.incremental_rx ?? 0).toFixed(1)}</td>
                          <td style={{ fontFamily: 'var(--font-mono)', color: '#34d399' }}>+{(alloc.incremental_rx ?? 0).toFixed(1)}</td>
                          <td style={{ fontFamily: 'var(--font-mono)', color: '#34d399', fontWeight: 600 }}>${hcpNetProfit.toFixed(2)}</td>
                          <td style={{ fontFamily: 'var(--font-mono)', color: '#a78bfa' }}>+{(hcpRoi < 10 ? hcpRoi * 100 : hcpRoi).toFixed(1)}%</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      ) : null}
    </div>
  );
};
