import React from 'react';
import './FilePreview.css';

const FilePreview = ({ fileId, fileName, fileType }) => {
  const isImage = fileType?.startsWith('image') || ['jpg', 'jpeg', 'png'].includes(fileType);
  const isVideo = fileType?.startsWith('video') || ['mp4', 'mov'].includes(fileType);
  const isPDF = fileType === 'pdf';

  const baseUrl = 'http://localhost:8000/api/upload'; // In a real app, this would be a specific download endpoint

  return (
    <div className="file-preview-card">
      <div className="preview-header">
        <span className="preview-icon">
          {isImage ? '🖼️' : isVideo ? '🎥' : isPDF ? '📄' : '📝'}
        </span>
        <span className="preview-filename">{fileName}</span>
      </div>
      
      <div className="preview-body">
        {isImage && (
          <img src={`${baseUrl}/${fileId}/content`} alt={fileName} className="image-preview" />
        )}
        {isVideo && (
          <video controls className="video-preview">
            <source src={`${baseUrl}/${fileId}/content`} type={`video/${fileType}`} />
            Your browser does not support the video tag.
          </video>
        )}
        {isPDF && (
          <div className="pdf-placeholder">
            <p>PDF Document</p>
            <a href={`${baseUrl}/${fileId}/content`} target="_blank" rel="noopener noreferrer">Open in new tab</a>
          </div>
        )}
        {!isImage && !isVideo && !isPDF && (
          <div className="generic-placeholder">
            <p>File content not previewable</p>
          </div>
        )}
      </div>
      
      <div className="preview-footer">
        <a href={`${baseUrl}/${fileId}/content`} download={fileName} className="download-link">
          Download File
        </a>
      </div>
    </div>
  );
};

export default FilePreview;
