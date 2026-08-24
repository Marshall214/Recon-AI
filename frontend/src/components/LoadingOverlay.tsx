import React from 'react';
import { Bot } from 'lucide-react';
import './LoadingOverlay.css';

interface LoadingOverlayProps {
  message?: string;
}

export const LoadingOverlay: React.FC<LoadingOverlayProps> = ({ 
  message = "AI is reconciling your data..." 
}) => {
  return (
    <div className="loading-overlay glass-panel">
      <div className="loading-content">
        <div className="icon-container">
          <Bot size={48} className="ai-icon" />
          <div className="loader-ring"></div>
        </div>
        <h3 className="loading-message">{message}</h3>
        <p className="loading-subtext">This might take a few seconds as we run multi-tier analysis.</p>
      </div>
    </div>
  );
};
