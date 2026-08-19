import React from 'react';
import { Layers } from 'lucide-react';

interface HeaderProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
}

export const Header: React.FC<HeaderProps> = ({ activeTab, setActiveTab }) => {

  const navItems = [
    { id: 'dashboard', label: 'Dashboard' },
    { id: 'allocation', label: 'Optimized Allocation' },
    { id: 'similarity', label: 'Similarity Explorer' },
    { id: 'what-if', label: 'What-If Simulator' },
    { id: 'governance', label: 'Governance & Audit' }
  ];

  return (
    <header className="app-header">
      <div className="header-inner">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '16px', paddingBottom: '16px' }}>
          {/* Brand & Title */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '14px', cursor: 'pointer' }} onClick={() => setActiveTab('dashboard')}>
            <div style={{ background: 'var(--color-primary)', width: '42px', height: '42px', borderRadius: '10px', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#ffffff', flexShrink: 0, boxShadow: '0 2px 6px rgba(0, 143, 140, 0.25)' }}>
              <Layers size={22} />
            </div>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <h1 style={{ fontSize: '28px', fontWeight: 700, letterSpacing: '-0.5px', color: 'var(--color-navy)', margin: 0, lineHeight: 1.1 }}>
                  SOROI
                </h1>
                <span style={{ fontSize: '11px', fontWeight: 600, letterSpacing: '0.4px', padding: '2px 8px', background: 'var(--color-primary-light)', color: 'var(--color-primary-dark)', borderRadius: '4px', textTransform: 'uppercase' }}>
                  PHARMA INTELLIGENCE
                </span>
              </div>
              <p style={{ fontSize: '14px', color: 'var(--color-text-secondary)', margin: '3px 0 0 0' }}>Commercial Sample Allocation & Dynamic Targeting Platform</p>
            </div>
          </div>
        </div>

        {/* Enterprise Navigation Tabs */}
        <nav style={{ display: 'flex', gap: '4px', overflowX: 'auto' }}>
          {navItems.map(item => {
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`nav-tab ${isActive ? 'active' : ''}`}
                style={{
                  fontSize: '14px',
                  fontWeight: isActive ? 600 : 500,
                  color: isActive ? 'var(--color-primary-dark)' : 'var(--color-text-secondary)',
                  borderBottom: isActive ? '2px solid var(--color-primary)' : '2px solid transparent',
                  padding: '12px 18px'
                }}
              >
                {item.label}
              </button>
            );
          })}
        </nav>
      </div>
    </header>
  );
};
