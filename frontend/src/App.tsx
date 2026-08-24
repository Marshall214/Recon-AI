import { useState } from 'react';
import { ShieldCheck, AlertCircle } from 'lucide-react';
import { FileUploadZone } from './components/FileUploadZone';
import { LoadingOverlay } from './components/LoadingOverlay';
import { ResultsDashboard } from './components/ResultsDashboard';
import { reconcileData } from './api';
import './App.css';

function App() {
  const [gatewayFile, setGatewayFile] = useState<File | null>(null);
  const [bankFile, setBankFile] = useState<File | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [results, setResults] = useState<any | null>(null);

  const handleReconcile = async () => {
    if (!gatewayFile || !bankFile) return;

    setIsLoading(true);
    setError(null);

    try {
      const data = await reconcileData(gatewayFile, bankFile);
      setResults(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An unknown error occurred');
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setGatewayFile(null);
    setBankFile(null);
    setResults(null);
    setError(null);
  };

  return (
    <div className="container">
      <header className="header">
        <h1>Recon-AI</h1>
        <p>Automated Financial Reconciliation & AI Anomaly Detection</p>
      </header>

      <main className="main-content">
        {!results && !isLoading && (
          <div className="upload-section fade-in-up">
            <div className="upload-grid">
              <FileUploadZone 
                id="gateway-upload"
                label="Gateway Data"
                description="Upload the transactions from your payment processor."
                onFileSelect={setGatewayFile}
                selectedFile={gatewayFile}
                iconColor="var(--accent-blue)"
              />
              <FileUploadZone 
                id="bank-upload"
                label="Bank Data"
                description="Upload the settlement statement from your bank."
                onFileSelect={setBankFile}
                selectedFile={bankFile}
                iconColor="var(--accent-green)"
              />
            </div>

            {error && (
              <div className="error-message glass-panel">
                <AlertCircle size={20} />
                <p>{error}</p>
              </div>
            )}

            <div className="action-row">
              <button 
                className="btn-primary run-btn"
                onClick={handleReconcile}
                disabled={!gatewayFile || !bankFile}
              >
                <ShieldCheck size={20} />
                Run AI Reconciliation
              </button>
            </div>
          </div>
        )}

        {isLoading && (
          <LoadingOverlay message="Running Tier 1 & Tier 2 Reconciliation..." />
        )}

        {results && !isLoading && (
          <div className="results-section fade-in-up">
            <div className="action-row top-action">
              <button className="btn-secondary" onClick={handleReset}>
                New Reconciliation
              </button>
            </div>
            <ResultsDashboard data={results} />
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
