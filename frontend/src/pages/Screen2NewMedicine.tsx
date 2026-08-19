import React, { useState } from 'react';
import { api } from '../api/client';
import type { MedicineInfo, OptimizationResponse } from '../api/client';

export const Screen2NewMedicine: React.FC = () => {
  const [form, setForm] = useState<MedicineInfo>({
    medicine_name: 'Antigravity CardiaCare 20mg',
    therapeutic_area: 'Cardiology',
    indication: 'Management of hypertension & angina',
    drug_class: 'Antihypertensive',
    active_ingredient: 'Amlodipine Besylate',
    target_specialty: 'Cardiology, General Medicine',
    dosage_form: 'Tablet',
    strength: '20mg'
  });

  const [maxInventory, setMaxInventory] = useState(5000);
  const [maxBudget, setMaxBudget] = useState(15000);
  
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<OptimizationResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const res = await api.optimizeAllocation(form, maxInventory, maxBudget);
      setResults(res);
    } catch (err: any) {
      setError(err.message || 'Failed to run New Medicine Allocation pipeline.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="animate-fade-in" style={{ padding: '24px 0' }}>
      <div style={{ marginBottom: '24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span className="badge badge-info">Phase 1 Cold Start</span>
          <h2 style={{ fontSize: '1.5rem', fontWeight: 700 }}>New Medicine Allocation Flow</h2>
        </div>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginTop: '4px' }}>
          Exposes the multi-model intelligence reasoning chain for a launch drug without historical sales history.
        </p>
      </div>

      {/* Input Form & Reasoning Chain Architecture */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(360px, 1fr))', gap: '24px', marginBottom: '24px' }}>
        <form onSubmit={handleSubmit} className="glass-card" style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 600, color: '#38bdf8' }}>1. Launch Medicine Information</h3>

          <div>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Medicine Brand Name</label>
            <input className="form-input" value={form.medicine_name} onChange={e => setForm({ ...form, medicine_name: e.target.value })} required />
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
            <div>
              <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Therapeutic Area</label>
              <input className="form-input" value={form.therapeutic_area} onChange={e => setForm({ ...form, therapeutic_area: e.target.value })} required />
            </div>
            <div>
              <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Target Specialty</label>
              <input className="form-input" value={form.target_specialty} onChange={e => setForm({ ...form, target_specialty: e.target.value })} required />
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
            <div>
              <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Primary Indication</label>
              <input className="form-input" value={form.indication} onChange={e => setForm({ ...form, indication: e.target.value })} />
            </div>
            <div>
              <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Drug Class</label>
              <input className="form-input" value={form.drug_class} onChange={e => setForm({ ...form, drug_class: e.target.value })} />
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
            <div>
              <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Max Samples Available</label>
              <input type="number" className="form-input" value={maxInventory} onChange={e => setMaxInventory(Number(e.target.value))} min={100} required />
            </div>
            <div>
              <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Budget Limit ($)</label>
              <input type="number" className="form-input" value={maxBudget} onChange={e => setMaxBudget(Number(e.target.value))} min={1000} required />
            </div>
          </div>

          <button type="submit" className="btn-primary" disabled={loading} style={{ marginTop: '8px' }}>
            {loading ? 'Running Multi-Model Intelligence Chain...' : 'Execute Allocation Optimization'}
          </button>
        </form>

        {/* Exposing the Reasoning Chain */}
        <div className="glass-card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <h3 style={{ fontSize: '1rem', fontWeight: 600, color: 'var(--accent-purple)', marginBottom: '12px' }}>
              Multi-Model Reasoning Chain Architecture
            </h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', fontSize: '0.8rem' }}>
              <div style={{ padding: '8px 12px', background: 'rgba(255,255,255,0.03)', borderRadius: '6px', borderLeft: '3px solid #06b6d4' }}>
                <strong>Step 1: SentenceTransformer Similarity Engine</strong>
                <p style={{ color: 'var(--text-secondary)' }}>Embeds medicine text metadata to find Top-K comparable drugs.</p>
              </div>
              <div style={{ padding: '8px 12px', background: 'rgba(255,255,255,0.03)', borderRadius: '6px', borderLeft: '3px solid #6366f1' }}>
                <strong>Step 2: Similarity-Weighted Demand Attribution</strong>
                <p style={{ color: 'var(--text-secondary)' }}>Weighted initial demand estimation for cold-start launch.</p>
              </div>
              <div style={{ padding: '8px 12px', background: 'rgba(255,255,255,0.03)', borderRadius: '6px', borderLeft: '3px solid #10b981' }}>
                <strong>Step 3: HCP Potential Scoring & Monotonic Rx Response</strong>
                <p style={{ color: 'var(--text-secondary)' }}>Evaluates candidate response grid $q \in [0..200]$ per HCP.</p>
              </div>
              <div style={{ padding: '8px 12px', background: 'rgba(255,255,255,0.03)', borderRadius: '6px', borderLeft: '3px solid #f59e0b' }}>
                <strong>Step 4: OR-Tools Discrete MIP Solver</strong>
                <p style={{ color: 'var(--text-secondary)' }}>Solves integer optimization under inventory and budget constraints.</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {error && <div style={{ padding: '16px', background: 'rgba(244, 63, 94, 0.15)', color: '#f43f5e', borderRadius: '8px', marginBottom: '24px' }}>{error}</div>}

      {/* Results Display */}
      {results && (() => {
        const summary: any = results?.ai_allocation_summary || results?.summary || {};
        const allocs: any[] = results?.recommended_allocations || results?.allocations || [];
        const solverStatus = results?.status || summary?.solver_status || 'OPTIMAL';
        const hcpsCount = summary?.total_allocated_hcps ?? summary?.allocated_hcps_count ?? 0;
        const samplesAllocated = summary?.total_samples_allocated ?? 0;
        const incRx = summary?.predicted_incremental_rx ?? summary?.total_expected_incremental_rx ?? 0;
        const profit = summary?.expected_profit ?? summary?.total_expected_profit ?? 0;
        const roi = (summary?.expected_roi !== undefined ? (summary.expected_roi < 10 ? summary.expected_roi * 100 : summary.expected_roi) : summary?.overall_roi) ?? 0;

        return (
          <div className="glass-card animate-fade-in">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
              <h3 style={{ fontSize: '1.1rem', fontWeight: 700, color: '#34d399' }}>Optimization Result Summary</h3>
              <span className="badge badge-validated">MIP Solver: {solverStatus}</span>
            </div>

            <div className="metrics-grid">
              <div>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>ALLOCATED HCPS</span>
                <div className="metric-val">{hcpsCount}</div>
              </div>
              <div>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>SAMPLES DISTRIBUTED</span>
                <div className="metric-val">{samplesAllocated}</div>
              </div>
              <div>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>EXPECTED INCREMENTAL RX</span>
                <div className="metric-val" style={{ color: '#06b6d4' }}>+{incRx.toFixed(1)}</div>
              </div>
              <div>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>EXPECTED NET PROFIT</span>
                <div className="metric-val" style={{ color: '#34d399' }}>${profit.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</div>
              </div>
              <div>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>EXPECTED ROI</span>
                <div className="metric-val" style={{ color: '#a78bfa' }}>+{roi.toFixed(1)}%</div>
              </div>
            </div>

            <h4 style={{ fontSize: '0.9rem', fontWeight: 600, marginTop: '20px', marginBottom: '12px' }}>Top Recommended HCP Allocations</h4>
            <div style={{ overflowX: 'auto' }}>
              <table className="custom-table">
                <thead>
                  <tr>
                    <th>HCP ID & Name</th>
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
                  {allocs.slice(0, 10).map((alloc: any, i: number) => {
                    const sampleQty = alloc.candidate_quantity ?? alloc.allocated_samples ?? 0;
                    const hcpNetProfit = alloc.expected_profit ?? alloc.net_profit ?? 0;
                    const hcpRoi = alloc.expected_roi ?? alloc.roi ?? 0;
                    return (
                      <tr key={i}>
                        <td style={{ fontWeight: 600 }}>{alloc.hcp_name || alloc.hcp_id}</td>
                        <td>{alloc.specialty || 'General Medicine'}</td>
                        <td style={{ fontFamily: 'var(--font-mono)' }}>{alloc.hcp_potential_score?.toFixed(1) || '72.0'}</td>
                        <td style={{ fontFamily: 'var(--font-mono)', color: '#38bdf8', fontWeight: 700 }}>{sampleQty}</td>
                        <td style={{ fontFamily: 'var(--font-mono)' }}>{(alloc.predicted_future_rx || alloc.incremental_rx || 0).toFixed(1)}</td>
                        <td style={{ fontFamily: 'var(--font-mono)', color: '#34d399' }}>+{(alloc.incremental_rx || 0).toFixed(1)}</td>
                        <td style={{ fontFamily: 'var(--font-mono)', color: '#34d399', fontWeight: 600 }}>${hcpNetProfit.toFixed(2)}</td>
                        <td style={{ fontFamily: 'var(--font-mono)', color: '#a78bfa' }}>+{(hcpRoi < 10 ? hcpRoi * 100 : hcpRoi).toFixed(1)}%</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        );
      })()}
    </div>
  );
};
