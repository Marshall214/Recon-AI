import React, { useCallback, useState } from 'react';
import { UploadCloud, FileJson, X } from 'lucide-react';
import './FileUploadZone.css';

interface FileUploadZoneProps {
  id: string;
  label: string;
  description: string;
  onFileSelect: (file: File | null) => void;
  selectedFile: File | null;
  iconColor?: string;
}

export const FileUploadZone: React.FC<FileUploadZoneProps> = ({
  id,
  label,
  description,
  onFileSelect,
  selectedFile,
  iconColor = "var(--accent-blue)"
}) => {
  const [isDragActive, setIsDragActive] = useState(false);

  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setIsDragActive(true);
    } else if (e.type === "dragleave") {
      setIsDragActive(false);
    }
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      if (file.name.endsWith('.csv')) {
        onFileSelect(file);
      } else {
        alert("Please upload a valid CSV file.");
      }
    }
  }, [onFileSelect]);

  const handleChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      if (file.name.endsWith('.csv')) {
        onFileSelect(file);
      } else {
        alert("Please upload a valid CSV file.");
      }
    }
  }, [onFileSelect]);

  return (
    <div className="upload-container">
      <h3 className="upload-label">{label}</h3>
      <p className="upload-description">{description}</p>
      
      {!selectedFile ? (
        <div 
          className={`upload-zone glass-panel glass-panel-interactive ${isDragActive ? 'active' : ''}`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
        >
          <input 
            type="file" 
            id={id} 
            accept=".csv"
            onChange={handleChange} 
            className="hidden-input"
          />
          <label htmlFor={id} className="upload-content">
            <UploadCloud size={48} color={iconColor} strokeWidth={1.5} />
            <p className="upload-text"><strong>Click to upload</strong> or drag and drop</p>
            <p className="upload-subtext">CSV (max. 10MB)</p>
          </label>
        </div>
      ) : (
        <div className="selected-file glass-panel">
          <div className="file-info">
            <FileJson size={24} color={iconColor} />
            <div className="file-details">
              <span className="file-name">{selectedFile.name}</span>
              <span className="file-size">{(selectedFile.size / 1024 / 1024).toFixed(2)} MB</span>
            </div>
          </div>
          <button 
            className="remove-btn" 
            onClick={() => onFileSelect(null)}
            title="Remove file"
          >
            <X size={20} />
          </button>
        </div>
      )}
    </div>
  );
};
