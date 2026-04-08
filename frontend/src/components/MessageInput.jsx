import React, { useState, useRef, useEffect } from 'react';
import './MessageInput.css';
import { Paperclip, Send, X, Loader2 } from 'lucide-react';

const MessageInput = ({ onSend, onUploadClick, attachments, onRemoveAttachment, isStreaming }) => {
  const [text, setText] = useState('');
  const textareaRef = useRef(null);

  const handleSend = () => {
    if ((text.trim() || attachments.length > 0) && !isStreaming) {
      onSend(text, attachments.map(a => a.id));
      setText('');
      // Reset height
      if (textareaRef.current) {
        textareaRef.current.style.height = 'auto';
      }
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  useEffect(() => {
    // Auto-resize textarea
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  }, [text]);

  return (
    <div className="input-container">
      {attachments.length > 0 && (
        <div className="attachments-preview">
          {attachments.map((file) => (
            <div key={file.id} className="attachment-item">
              <span className="file-icon">
                {file.type.startsWith('image') ? '🖼️' : '📄'}
              </span>
              <span className="file-name">{file.name}</span>
              <button 
                className="remove-file-btn" 
                onClick={() => onRemoveAttachment(file.id)}
              >
                <X size={14} />
              </button>
            </div>
          ))}
        </div>
      )}
      
      <div className="input-wrapper">
        <button 
          className="attach-btn" 
          onClick={onUploadClick}
          title="Attach file"
          disabled={isStreaming}
        >
          <Paperclip size={20} />
        </button>
        
        <textarea
          ref={textareaRef}
          className="message-textarea"
          placeholder="Type a message..."
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          rows="1"
          disabled={isStreaming}
        />
        
        <button 
          className={`send-btn ${(!text.trim() && attachments.length === 0) || isStreaming ? 'disabled' : ''}`}
          onClick={handleSend}
          disabled={(!text.trim() && attachments.length === 0) || isStreaming}
        >
          {isStreaming ? (
            <Loader2 className="animate-spin" size={18} />
          ) : (
            <Send size={18} />
          )}
        </button>
      </div>
    </div>
  );
};

export default MessageInput;
