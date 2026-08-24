import React, { useState } from 'react';
import { ChevronDown, ChevronUp, AlertCircle, CheckCircle2 } from 'lucide-react';
import './DataTable.css';

interface DataTableProps {
  data: any[];
  type: 'ledger' | 'audit';
}

export const DataTable: React.FC<DataTableProps> = ({ data, type }) => {
  const [expandedRow, setExpandedRow] = useState<number | null>(null);

  if (!data || data.length === 0) {
    return (
      <div className="empty-state glass-panel">
        <p>No records found.</p>
      </div>
    );
  }

  const toggleRow = (index: number) => {
    if (expandedRow === index) {
      setExpandedRow(null);
    } else {
      setExpandedRow(index);
    }
  };

  const getStatusBadge = (status: string | undefined, category: string | undefined) => {
    if (status === 'MATCHED_DETERMINISTIC') {
      return <span className="badge badge-success"><CheckCircle2 size={14} /> MATCHED</span>;
    }
    if (status === 'UNMATCHED_EXCEPTION') {
      return <span className="badge badge-warning"><AlertCircle size={14} /> UNMATCHED</span>;
    }
    if (category) {
      return <span className="badge badge-warning"><AlertCircle size={14} /> {category.replaceAll('_', ' ')}</span>;
    }
    return <span className="badge badge-error">UNKNOWN</span>;
  };

  if (type === 'ledger') {
    return (
      <div className="table-container glass-panel">
        <table className="data-table">
          <thead>
            <tr>
              <th>Date</th>
              <th>Method</th>
              <th>Gross</th>
              <th>Expected Net</th>
              <th>Settled</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {data.map((row, i) => (
              <tr key={i}>
                <td>{row.transaction_date}</td>
                <td>{row.payment_method}</td>
                <td>${row.gross_amount?.toFixed(2)}</td>
                <td>${row.expected_net?.toFixed(2)}</td>
                <td>{row.bank_amount_settled ? `$${row.bank_amount_settled.toFixed(2)}` : '-'}</td>
                <td>{getStatusBadge(row.status, undefined)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }

  // Audit view with expandable rows
  return (
    <div className="table-container glass-panel">
      <table className="data-table">
        <thead>
          <tr>
            <th></th>
            <th>Description</th>
            <th>Amount</th>
            <th>Category</th>
            <th>Confidence</th>
          </tr>
        </thead>
        <tbody>
          {data.map((row, i) => (
            <React.Fragment key={i}>
              <tr className="expandable-row" onClick={() => toggleRow(i)}>
                <td className="chevron-cell">
                  {expandedRow === i ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
                </td>
                <td className="desc-cell">{row.record_description}</td>
                <td>${row.amount?.toFixed(2)}</td>
                <td>{getStatusBadge(undefined, row.category)}</td>
                <td>
                  <div className="confidence-bar-container">
                    <div 
                      className="confidence-bar" 
                      style={{ 
                        width: `${(row.confidence_score || 0) * 100}%`,
                        backgroundColor: row.confidence_score > 0.8 ? 'var(--accent-green)' : 'var(--accent-amber)'
                      }}
                    />
                    <span className="confidence-text">{((row.confidence_score || 0) * 100).toFixed(0)}%</span>
                  </div>
                </td>
              </tr>
              {expandedRow === i && (
                <tr className="expanded-content">
                  <td colSpan={5}>
                    <div className="ai-explanation">
                      <div className="explanation-block">
                        <h4>AI Analysis</h4>
                        <p>{row.explanation}</p>
                      </div>
                      <div className="action-block">
                        <h4>Recommended Action</h4>
                        <p>{row.action}</p>
                      </div>
                    </div>
                  </td>
                </tr>
              )}
            </React.Fragment>
          ))}
        </tbody>
      </table>
    </div>
  );
};
