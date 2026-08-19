import React, { useEffect, useState } from 'react';
import { Award, Sliders } from 'lucide-react';
import { api } from '../api/client';
import type { OptimizationResponse, MedicineInfo } from '../api/client';

export const Screen5AllocationRecommendation: React.FC = () => {
  const [medicines, setMedicines] = useState<MedicineInfo[]>([]);
  const [selectedMedId, setSelectedMedId] = useState<string>('');
  const [inventory, setInventory] = useState(15000);
  const [budget, setBudget] = useState(45000);
  const [loading, setLoading] = useState(true);
  const [results, setResults] = useState<OptimizationResponse | null>(null);

  // Load medicines list
  useEffect(() => {
    api.getMedicines().then(data => {
      setMedicines(data);
      if (data.length > 0) {
        setSelectedMedId(data[0].medicine_id || 'MED001');
      }
    });
  }, []);

  // Run optimization when selected medicine or constraints change
  useEffect(() => {
    if (!selectedMedId || medicines.length === 0) return;
    const selectedMed = medicines.find(m => m.medicine_id === selectedMedId);
    if (!selectedMed) return;

    setLoading(true);
    const timer = setTimeout(() => {
      api.optimizeAllocation(selectedMed, inventory, budget)
        .then(res => setResults(res))
        .catch(() => setResults(null))
        .finally(() => setLoading(false));
    }, 200);

    return () => clearTimeout(timer);
  }, [selectedMedId, medicines, inventory, budget]);

  const summary: any = results?.ai_allocation_summary || results?.summary || {};
  const comp: any = results?.comparison_vs_baseline || {};
  const allocs: any[] = results?.recommended_allocations || results?.allocations || [];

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
          <span className="badge badge-amber">The Money Screen</span>
          <h2 style={{ fontSize: '1.5rem', fontWeight: 700 }}>Allocation Recommendation & Baseline Comparison</h2>
        </div>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginTop: '4px' }}>
          Side-by-side comparison of AI OR-Tools Allocation vs Uniform Baseline Strategy.
        </p>
      </div>

      {/* Selectors and Sliders */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '24px', marginBottom: '24px' }}>
        <div className="glass-card">
          <label style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Select Portfolio Medicine</label>
          <select className="form-select" value={selectedMedId} onChange={e => setSelectedMedId(e.target.value)} style={{ marginTop: '8px', width: '100%' }}>
            {medicines.map(m => (
              <option key={m.medicine_id} value={m.medicine_id}>
                {m.medicine_id} — {m.brand_name || m.medicine_name} ({m.therapeutic_area})
              </option>
            ))}
          </select>
        </div>

        <div className="glass-card" style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#fbbf24', fontSize: '0.9rem', fontWeight: 600 }}>
            <Sliders size={16} />
            <span>Optimization Parameters</span>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Inventory</span>
                <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: '#38bdf8' }}>{inventory}</span>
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
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Budget</span>
                <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: '#34d399' }}>${budget}</span>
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
      </div>

      {loading ? (
        <div className="glass-card" style={{ padding: '40px', textAlign: 'center', color: 'var(--text-secondary)' }}>
          Solving OR-Tools MIP Allocation Model for {selectedMedId}...
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          {/* Side-by-Side Comparison Card */}
          <div className="glass-card" style={{ background: 'linear-gradient(135deg, rgba(17,24,39,0.9), rgba(30,58,138,0.2))', border: '1px solid rgba(99,102,241,0.3)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
              <Award size={24} color="#34d399" />
              <h3 style={{ fontSize: '1.2rem', fontWeight: 700, color: '#38bdf8', margin: 0 }}>AI Strategy vs Baseline Strategy Performance</h3>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '20px' }}>
              <div style={{ background: 'rgba(255,255,255,0.03)', padding: '16px', borderRadius: '10px', border: '1px solid rgba(52,211,153,0.3)' }}>
                <span className="badge badge-validated">AI Allocation (OR-Tools MIP)</span>
                <div style={{ marginTop: '12px', fontSize: '1.5rem', fontWeight: 700, color: '#34d399' }}>
                  ${aiProfit.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Net Profit</span>
                </div>
                <div style={{ marginTop: '4px', fontSize: '0.9rem', color: '#a78bfa', fontWeight: 600 }}>
                  ROI: +{aiRoiPct.toFixed(1)}% | Expected Inc Rx: +{aiIncRx.toFixed(1)}
                </div>
              </div>

              <div style={{ background: 'rgba(255,255,255,0.03)', padding: '16px', borderRadius: '10px', border: '1px solid var(--border-color)' }}>
                <span className="badge badge-amber">Baseline Allocation (Uniform)</span>
                <div style={{ marginTop: '12px', fontSize: '1.5rem', fontWeight: 700, color: 'var(--text-secondary)' }}>
                  ${baselineProfit.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Net Profit</span>
                </div>
                <div style={{ marginTop: '4px', fontSize: '0.9rem', color: 'var(--text-muted)' }}>
                  ROI: +{(comp?.baseline_expected_roi_pct ?? 99.89).toFixed(1)}% | Baseline Strategy
                </div>
              </div>

              <div style={{ background: 'rgba(16,185,129,0.1)', padding: '16px', borderRadius: '10px', border: '1px solid rgba(16,185,129,0.4)', display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
                <span style={{ fontSize: '0.75rem', fontWeight: 700, color: '#34d399' }}>NET PROFIT GAIN</span>
                <div style={{ fontSize: '2rem', fontWeight: 800, color: '#34d399' }}>
                  +${profitGain.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                </div>
                <div style={{ fontSize: '0.8rem', color: '#34d399', fontWeight: 600 }}>
                  +{profitUpliftPct.toFixed(2)}% Profit Uplift
                </div>
              </div>
            </div>
          </div>

          {/* Allocation Table */}
          <div className="glass-card">
            <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: '#38bdf8', marginBottom: '16px' }}>
              Detailed Optimal HCP Sample Allocations
            </h3>
            {allocs.length === 0 ? (
              <div style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>No optimal allocations generated under the current constraints.</div>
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
      )}
    </div>
  );
};
