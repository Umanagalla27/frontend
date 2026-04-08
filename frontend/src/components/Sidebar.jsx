import React from 'react';
import './Sidebar.css';
import { Plus, MessageSquare, Trash2 } from 'lucide-react';

const Sidebar = ({ sessions, currentSessionId, onSessionSelect, onNewChat, onDeleteSession }) => {
  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <button className="new-chat-btn" onClick={onNewChat}>
          <Plus size={18} />
          <span>New Chat</span>
        </button>
      </div>
      
      <div className="sessions-list">
        {sessions.map((session) => (
          <div 
            key={session.id} 
            className={`session-item ${currentSessionId === session.id ? 'active' : ''}`}
            onClick={() => onSessionSelect(session.id)}
          >
            <div className="session-content">
              <MessageSquare size={16} className="session-icon" />
              <div className="session-info">
                <span className="session-title">{session.title || 'New Chat'}</span>
                <span className="session-time">
                  {new Date(session.updated_at).toLocaleDateString([], { month: 'short', day: 'numeric' })}
                </span>
              </div>
            </div>
            <button 
              className="delete-session-btn" 
              onClick={(e) => {
                e.stopPropagation();
                if (window.confirm('Delete this chat?')) {
                  onDeleteSession(session.id);
                }
              }}
              title="Delete session"
            >
              <Trash2 size={14} />
            </button>
          </div>
        ))}
      </div>
    </aside>
  );
};

export default Sidebar;
