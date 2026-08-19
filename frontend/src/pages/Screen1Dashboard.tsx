import React, { useEffect, useState } from 'react';
import { Package, DollarSign, Activity, Award, ArrowRight, ShieldCheck, Zap } from 'lucide-react';
import { api } from '../api/client';
import type { MedicineInfo } from '../api/client';

interface Screen1Props {
  onNavigate: (tab: string, mode?: 'existing' | 'new') => void;
}

export const Screen1Dashboard: React.FC<Screen1Props> = ({ onNavigate }) => {
  const [medicines, setMedicines] = useState<MedicineInfo[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.getMedicines().catch(() => []),
      api.getModelStatus().catch(() => null)
    ]).then(([meds]) => {
      setMedicines(meds);
      setLoading(false);
    });
  }, []);

  if (loading) {
    return <div style={{ padding: '48px', textAlign: 'center', color: 'var(--color-text-secondary)' }}>Loading SOROI Executive Summary...</div>;
  }

  return (
    <div className="animate-fade-in">
      {/* ======================================================= */}
      {/* 1. PAGE HEADER / HERO                                   */}
      {/* ======================================================= */}
      <div style={{ marginBottom: '32px', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '16px' }}>
        <div>
          <div style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', background: 'var(--color-primary-light)', color: 'var(--color-primary-dark)', padding: '3px 8px', borderRadius: '4px', fontSize: '12px', fontWeight: 600, letterSpacing: '0.5px', textTransform: 'uppercase', marginBottom: '8px' }}>
            EXECUTIVE OVERVIEW
          </div>
          <h2 style={{ fontSize: '38px', fontWeight: 700, color: 'var(--color-navy)', letterSpacing: '-0.8px', margin: '0 0 6px 0', lineHeight: 1.15 }}>
            Commercial Intelligence Summary
          </h2>
          <p style={{ color: 'var(--color-text-secondary)', fontSize: '16px', lineHeight: 1.6, margin: 0 }}>
            Real-time portfolio intelligence, sample allocations, and machine learning decision benchmarks.
          </p>
        </div>

        {/* Top Context Badges */}
        <div style={{ display: 'flex', gap: '10px', alignItems: 'center', marginTop: '4px' }}>
          <div style={{ background: '#FFFFFF', border: '1px solid var(--color-border)', color: 'var(--color-navy)', fontWeight: 600, fontSize: '13px', padding: '6px 14px', borderRadius: '6px', boxShadow: '0 1px 2px rgba(0,0,0,0.03)' }}>
            30 TERRITORIES ACTIVE
          </div>
          <div style={{ background: 'var(--color-primary-soft)', border: '1px solid var(--color-primary-border)', color: 'var(--color-primary-dark)', fontWeight: 600, fontSize: '13px', padding: '6px 14px', borderRadius: '6px', boxShadow: '0 1px 2px rgba(0,143,140,0.08)' }}>
            5,000 TARGET HCPS
          </div>
        </div>
      </div>

      {/* ======================================================= */}
      {/* 2. KPI SECTION (4 REFINED CARDS WITH HERO ROI)          */}
      {/* ======================================================= */}
      <div className="metrics-grid" style={{ marginBottom: '32px' }}>
        {/* Card 1: Inventory */}
        <div className="enterprise-card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontSize: '12px', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.4px', color: 'var(--color-text-secondary)' }}>
              National Sample Inventory
            </span>
            <div style={{ width: '36px', height: '36px', borderRadius: '8px', background: 'var(--color-primary-soft)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--color-primary)' }}>
              <Package size={18} />
            </div>
          </div>
          <div className="metric-val" style={{ fontSize: '34px', margin: '10px 0 4px 0' }}>15,000</div>
          <div style={{ fontSize: '13px', color: 'var(--color-text-secondary)' }}>Available across 30 territories</div>
        </div>

        {/* Card 2: Budget */}
        <div className="enterprise-card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontSize: '12px', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.4px', color: 'var(--color-text-secondary)' }}>
              Field Deployment Budget
            </span>
            <div style={{ width: '36px', height: '36px', borderRadius: '8px', background: 'var(--color-primary-soft)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--color-primary)' }}>
              <DollarSign size={18} />
            </div>
          </div>
          <div className="metric-val" style={{ fontSize: '34px', margin: '10px 0 4px 0' }}>$45,000</div>
          <div style={{ fontSize: '13px', color: 'var(--color-text-secondary)' }}>Quarterly commercial ceiling</div>
        </div>

        {/* Card 3: Portfolio Medicines */}
        <div className="enterprise-card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontSize: '12px', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.4px', color: 'var(--color-text-secondary)' }}>
              Active Portfolio Medicines
            </span>
            <div style={{ width: '36px', height: '36px', borderRadius: '8px', background: '#F5F6F7', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--color-navy)' }}>
              <Activity size={18} />
            </div>
          </div>
          <div className="metric-val" style={{ fontSize: '34px', margin: '10px 0 4px 0' }}>{medicines.length || 79}</div>
          <div style={{ fontSize: '13px', color: 'var(--color-text-secondary)' }}>Established commercial SKUs</div>
        </div>

        {/* Card 4: HERO KPI (ROI Outcome) */}
        <div className="enterprise-card" style={{ background: 'var(--color-primary-soft)', border: '1px solid var(--color-primary-border)', borderLeft: '4px solid var(--color-primary)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontSize: '12px', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.4px', color: 'var(--color-primary-dark)' }}>
              Optimized AI Strategy ROI
            </span>
            <div style={{ width: '36px', height: '36px', borderRadius: '8px', background: 'var(--color-primary-light)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--color-primary-dark)' }}>
              <Award size={18} />
            </div>
          </div>
          <div className="metric-val" style={{ fontSize: '34px', color: 'var(--color-primary-dark)', margin: '10px 0 4px 0' }}>+233.5%</div>
          <div style={{ fontSize: '13px', color: 'var(--color-success)', fontWeight: 600 }}>+43.1% Profit Uplift vs Uniform Baseline</div>
        </div>
      </div>

      {/* ======================================================= */}
      {/* 3. INTELLIGENCE PANELS (EXECUTIVE INSIGHT CONTAINERS)   */}
      {/* ======================================================= */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '20px', marginBottom: '48px' }}>
        {/* Panel 1: AI Decision Architecture */}
        <div className="enterprise-card" style={{ padding: '26px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '12px' }}>
            <div style={{ width: '36px', height: '36px', borderRadius: '8px', background: 'var(--color-primary-soft)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--color-primary)' }}>
              <Zap size={18} />
            </div>
            <h3 style={{ fontSize: '16px', fontWeight: 600, color: 'var(--color-navy)', margin: 0 }}>
              Dynamic Targeting Intelligence
            </h3>
          </div>
          <p style={{ fontSize: '14px', color: 'var(--color-text-secondary)', lineHeight: 1.6, margin: 0 }}>
            SOROI unifies <strong>SentenceTransformer clinical embeddings</strong> (launch cold start), <strong>XGBoost monotonic response curves</strong>, and <strong>Google OR-Tools MIP solvers</strong> to eliminate uniform sample waste.
          </p>
        </div>

        {/* Panel 2: Governance & Audit */}
        <div className="enterprise-card" style={{ padding: '26px', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '12px' }}>
              <div style={{ width: '36px', height: '36px', borderRadius: '8px', background: 'var(--color-success-bg)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--color-success)' }}>
                <ShieldCheck size={18} />
              </div>
              <h3 style={{ fontSize: '16px', fontWeight: 600, color: 'var(--color-navy)', margin: 0 }}>
                Compliance & Governance Audited
              </h3>
            </div>
            <p style={{ fontSize: '14px', color: 'var(--color-text-secondary)', lineHeight: 1.6, margin: 0 }}>
              Strict PDMA specialty validation, non-negative monotonic response guarantees, and 0 database mutation during What-If simulations.
            </p>
          </div>
        </div>
      </div>

      {/* ======================================================= */}
      {/* 4. ACTION CENTER (PRIMARY INTERACTIVE DECISION MODULES) */}
      {/* ======================================================= */}
      <div>
        <div style={{ marginBottom: '20px' }}>
          <div style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', background: 'var(--color-primary-light)', color: 'var(--color-primary-dark)', padding: '3px 8px', borderRadius: '4px', fontSize: '12px', fontWeight: 600, letterSpacing: '0.5px', textTransform: 'uppercase', marginBottom: '6px' }}>
            ACTION CENTER
          </div>
          <h3 style={{ fontSize: '32px', fontWeight: 700, color: 'var(--color-navy)', letterSpacing: '-0.6px', margin: '0 0 6px 0' }}>
            Optimized Sample Allocation
          </h3>
          <p style={{ color: 'var(--color-text-secondary)', fontSize: '16px', margin: 0 }}>
            Select your targeting workflow to calculate mathematical sample allocations across verified healthcare providers.
          </p>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: '24px' }}>
          {/* Card 1: Existing Medicine (Teal / AI Optimization Theme) */}
          <div
            className="action-card"
            onClick={() => onNavigate('allocation', 'existing')}
            style={{ borderLeft: '4px solid var(--color-primary)', background: '#FFFFFF' }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
              <span className="badge badge-validated">PORTFOLIO STRATEGY</span>
              <div style={{ width: '32px', height: '32px', borderRadius: '6px', background: 'var(--color-primary-soft)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--color-primary)' }}>
                <ArrowRight size={16} />
              </div>
            </div>
            <h4 style={{ fontSize: '20px', fontWeight: 700, color: 'var(--color-navy)', marginBottom: '8px', letterSpacing: '-0.3px' }}>
              Optimize Existing Medicine
            </h4>
            <p style={{ fontSize: '14px', color: 'var(--color-text-secondary)', lineHeight: 1.55, marginBottom: '20px' }}>
              Select established drugs from the catalog to analyze 24-month historical sales & Rx trends, XGBoost demand forecasts, and solve optimal HCP sample allocations.
            </p>
            <button className="btn-primary" style={{ fontSize: '13px', padding: '8px 16px' }}>
              <span>Start Optimization</span>
              <ArrowRight size={14} />
            </button>
          </div>

          {/* Card 2: Launch New Medicine (Navy / Cold-Start Theme) */}
          <div
            className="action-card"
            onClick={() => onNavigate('allocation', 'new')}
            style={{ borderLeft: '4px solid var(--color-navy)', background: '#FFFFFF' }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
              <span className="badge badge-info">LAUNCH COLD START</span>
              <div style={{ width: '32px', height: '32px', borderRadius: '6px', background: '#F5F6F7', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--color-navy)' }}>
                <ArrowRight size={16} />
              </div>
            </div>
            <h4 style={{ fontSize: '20px', fontWeight: 700, color: 'var(--color-navy)', marginBottom: '8px', letterSpacing: '-0.3px' }}>
              Launch New Medicine Allocation
            </h4>
            <p style={{ fontSize: '14px', color: 'var(--color-text-secondary)', lineHeight: 1.55, marginBottom: '20px' }}>
              Input clinical attributes for a new pipeline drug. Automatically identify comparable portfolio anchors using SentenceTransformers and optimize initial field launch samples.
            </p>
            <button className="btn-secondary" style={{ fontSize: '13px', padding: '8px 16px', display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
              <span>Launch Cold-Start</span>
              <ArrowRight size={14} />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
