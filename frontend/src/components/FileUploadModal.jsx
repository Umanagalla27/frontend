import React, { useState, useRef } from 'react';
import './FileUploadModal.css';

const FileUploadModal = ({ isOpen, onClose, onUpload }) => {
  const [file, setFile] = useState(null);
  const [isDragging, setIsSidebarOpen] = useState(false);
  const [uploading, setIsUploading] = useState(false);
  const fileInputRef = useRef(null);

  if (!isOpen) return null;

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      setFile(selectedFile);
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsSidebarOpen(true);
  };

  const handleDragLeave = () => {
    setIsSidebarOpen(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsSidebarOpen(false);
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile) {
      setFile(droppedFile);
    }
  };

  const handleSubmit = async () => {
    if (!file) return;
    
    setIsUploading(true);
    try {
      await onUpload(file);
      setFile(null);
      onClose();
    } catch (error) {
      console.error('Upload failed:', error);
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h3>Upload File</h3>
          <button className="close-modal-btn" onClick={onClose}>×</button>
        </div>
        
        <div 
          className={`upload-zone ${isDragging ? 'dragging' : ''} ${file ? 'has-file' : ''}`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
        >
          <input 
            type="file" 
            ref={fileInputRef} 
            onChange={handleFileChange} 
            style={{ display: 'none' }}
          />
          
          {file ? (
            <div className="file-info">
              <span className="file-icon">
                {file.type.startsWith('image') ? '🖼️' : '📄'}
              </span>
              <span className="file-name">{file.name}</span>
              <span className="file-size">({(file.size / 1024).toFixed(1)} KB)</span>
            </div>
          ) : (
            <div className="upload-prompt">
              <span className="upload-icon">☁️</span>
              <p>Drag & drop a file here or click to browse</p>
              <span className="supported-types">PDF, DOCX, TXT, JPG, PNG, MP4</span>
            </div>
          )}
        </div>
        
        <div className="modal-footer">
          <button className="cancel-btn" onClick={onClose}>Cancel</button>
          <button 
            className={`upload-btn ${!file || uploading ? 'disabled' : ''}`}
            onClick={handleSubmit}
            disabled={!file || uploading}
          >
            {uploading ? 'Uploading...' : 'Upload'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default FileUploadModal;
