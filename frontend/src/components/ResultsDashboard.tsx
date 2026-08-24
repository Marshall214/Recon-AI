import React, { useState } from 'react';
import { Database, FileDigit, BrainCircuit } from 'lucide-react';
import { DataTable } from './DataTable';
import './ResultsDashboard.css';

interface ResultsDashboardProps {
  data: any;
}

export const ResultsDashboard: React.FC<ResultsDashboardProps> = ({ data }) => {
  const [activeTab, setActiveTab] = useState<'ledger' | 'audit'>('ledger');
  const metrics = data.metrics;

  return (
    <div className="dashboard fade-in-up">
      {/* Metrics Row */}
      <div className="metrics-grid">
        <div className="metric-card glass-panel">
          <div className="metric-icon-wrapper blue">
            <Database size={24} />
          </div>
          <div className="metric-content">
            <p className="metric-label">Total Processed Rows</p>
            <h2 className="metric-value">{metrics.total_gateway_rows + metrics.total_bank_rows}</h2>
          </div>
        </div>
        
        <div className="metric-card glass-panel">
          <div className="metric-icon-wrapper green">
            <FileDigit size={24} />
          </div>
          <div className="metric-content">
            <p className="metric-label">Deterministic Matches</p>
            <h2 className="metric-value">{metrics.deterministic_matches}</h2>
          </div>
        </div>

        <div className="metric-card glass-panel">
          <div className="metric-icon-wrapper amber">
            <BrainCircuit size={24} />
          </div>
          <div className="metric-content">
            <p className="metric-label">AI Exceptions Audit</p>
            <h2 className="metric-value">{metrics.unresolved_exceptions}</h2>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="tabs-container">
        <button 
          className={`tab-btn ${activeTab === 'ledger' ? 'active' : ''}`}
          onClick={() => setActiveTab('ledger')}
        >
          Reconciliation Ledger
        </button>
        <button 
          className={`tab-btn ${activeTab === 'audit' ? 'active' : ''}`}
          onClick={() => setActiveTab('audit')}
        >
          AI Discrepancy Audit
          {metrics.unresolved_exceptions > 0 && (
            <span className="tab-badge">{metrics.unresolved_exceptions}</span>
          )}
        </button>
      </div>

      {/* Data View */}
      <div className="data-view">
        {activeTab === 'ledger' ? (
          <DataTable data={data.reconciliation_ledger} type="ledger" />
        ) : (
          <DataTable data={data.ai_discrepancy_audit} type="audit" />
        )}
      </div>
    </div>
  );
};
