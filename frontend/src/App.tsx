import React, { useState } from 'react';
import { Header } from './components/Header';
import { Screen1Dashboard } from './pages/Screen1Dashboard';
import { ScreenOptimizedAllocation } from './pages/ScreenOptimizedAllocation';
import { Screen4SimilarityExplorer } from './pages/Screen4SimilarityExplorer';
import { Screen6WhatIfSimulator } from './pages/Screen6WhatIfSimulator';
import { Screen7ExplainabilityGovernance } from './pages/Screen7ExplainabilityGovernance';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [allocationMode, setAllocationMode] = useState<'existing' | 'new'>('existing');

  const handleNavigate = (tab: string, mode?: 'existing' | 'new') => {
    if (tab === 'allocation' && mode) {
      setAllocationMode(mode);
    }
    setActiveTab(tab);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const renderTab = () => {
    switch (activeTab) {
      case 'dashboard':
        return <Screen1Dashboard onNavigate={handleNavigate} />;
      case 'allocation':
        return <ScreenOptimizedAllocation key={allocationMode} initialMode={allocationMode} />;
      case 'similarity':
        return <Screen4SimilarityExplorer />;
      case 'what-if':
        return <Screen6WhatIfSimulator />;
      case 'governance':
        return <Screen7ExplainabilityGovernance />;
      default:
        return <Screen1Dashboard onNavigate={handleNavigate} />;
    }
  };

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', background: 'var(--color-background)' }}>
      <Header activeTab={activeTab} setActiveTab={tab => handleNavigate(tab)} />
      <main style={{ flex: 1, maxWidth: '1240px', width: '100%', margin: '0 auto', padding: '24px 24px 48px 24px' }}>
        {renderTab()}
      </main>
      <footer style={{ borderTop: '1px solid var(--color-border)', background: 'var(--color-surface)', padding: '16px 24px', textAlign: 'center', fontSize: '0.75rem', color: 'var(--color-text-secondary)' }}>
        SOROI Pharmaceutical Sample Allocation Intelligence Platform • Production Candidate v1.0.0 • Dynamic Targeting Engine
      </footer>
    </div>
  );
};

export default App;
