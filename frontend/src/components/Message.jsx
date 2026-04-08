import React from 'react';
import './Message.css';
import MarkdownRenderer from './MarkdownRenderer';
import { motion } from 'framer-motion';
import { User, Bot, FileText, Download } from 'lucide-react';

const Message = ({ message }) => {
  const isUser = message.role === 'user';

  return (
    <motion.div 
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className={`message-container ${isUser ? 'user' : 'assistant'}`}
    >
      <div className="message-wrapper">
        <div className={`message-avatar ${isUser ? 'user' : 'assistant'}`}>
          {isUser ? <User size={18} /> : <Bot size={18} />}
        </div>
        <div className="message-bubble-container">
          <div className="message-bubble">
            <div className="message-content">
              <MarkdownRenderer content={message.content} />
            </div>
            
            {message.file_ids && message.file_ids.length > 0 && (
              <div className="message-attachments">
                {message.file_ids.map(id => (
                  <div key={id} className="attachment-card">
                    <FileText size={16} className="text-primary" />
                    <span className="attachment-name">Document Attached</span>
                    <button className="download-btn" title="Download">
                      <Download size={14} />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
          <div className="message-info">
            <span className="message-timestamp">
              {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
            </span>
          </div>
        </div>
      </div>
    </motion.div>
  );
};

export default Message;
