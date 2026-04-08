import React, { useState } from 'react';
import './Layout.css';
import Sidebar from './Sidebar';

const Layout = ({ children, sessions, currentSessionId, onSessionSelect, onNewChat, onDeleteSession }) => {
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);

  return (
    <div className="layout-container">
      <div className={`sidebar-wrapper ${isSidebarOpen ? 'open' : 'closed'}`}>
        <Sidebar 
          sessions={sessions}
          currentSessionId={currentSessionId}
          onSessionSelect={onSessionSelect}
          onNewChat={onNewChat}
          onDeleteSession={onDeleteSession}
        />
      </div>
      
      <div className="main-content">
        <header className="layout-header">
          <button 
            className="toggle-sidebar-btn" 
            onClick={() => setIsSidebarOpen(!isSidebarOpen)}
          >
            {isSidebarOpen ? '←' : '→'}
          </button>
          <h1>AI Multi-Modal Chatbot</h1>
          <div className="header-actions">
            <button className="settings-btn" title="Settings">⚙️</button>
          </div>
        </header>
        
        <main className="chat-area">
          {children}
        </main>
      </div>
    </div>
  );
};

export default Layout;
