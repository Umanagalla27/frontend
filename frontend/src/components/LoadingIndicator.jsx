import React from 'react';
import './LoadingIndicator.css';

export const TypingIndicator = () => {
  return (
    <div className="typing-indicator">
      <div className="dot"></div>
      <div className="dot"></div>
      <div className="dot"></div>
    </div>
  );
};

export const SkeletonLoader = ({ type = 'message' }) => {
  if (type === 'session') {
    return (
      <div className="skeleton-session">
        <div className="skeleton-line title"></div>
        <div className="skeleton-line subtitle"></div>
      </div>
    );
  }

  return (
    <div className={`skeleton-message ${type}`}>
      <div className="skeleton-avatar"></div>
      <div className="skeleton-content">
        <div className="skeleton-line"></div>
        <div className="skeleton-line short"></div>
      </div>
    </div>
  );
};

const LoadingIndicator = () => {
  return (
    <div className="loading-spinner">
      <div className="spinner"></div>
    </div>
  );
};

export default LoadingIndicator;
