import React, { useState, useEffect, useRef } from 'react';
import Layout from './components/Layout';
import Message from './components/Message';
import MessageInput from './components/MessageInput';
import FileUploadModal from './components/FileUploadModal';
import { NotificationContainer } from './components/Notification';
import { TypingIndicator, SkeletonLoader } from './components/LoadingIndicator';
import ErrorBoundary from './components/ErrorBoundary';
import { api } from './services/api';
import './App.css';

function App() {
  const [sessions, setSessions] = useState([]);
  const [currentSessionId, setCurrentSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);
  const [attachments, setAttachments] = useState([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [isLoadingHistory, setIsLoadingHistory] = useState(false);
  const [notifications, setNotifications] = useState([]);
  
  const messagesEndRef = useRef(null);

  // Load sessions on mount
  useEffect(() => {
    loadSessions();
  }, []);

  // Load messages when session changes
  useEffect(() => {
    if (currentSessionId) {
      loadMessages(currentSessionId);
    } else {
      setMessages([]);
    }
  }, [currentSessionId]);

  // Scroll to bottom on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isStreaming]);

  const loadSessions = async () => {
    try {
      const data = await api.getSessions();
      setSessions(data);
      if (data.length > 0 && !currentSessionId) {
        setCurrentSessionId(data[0].id);
      }
    } catch (error) {
      addNotification('Failed to load chat history', 'error');
    }
  };

  const loadMessages = async (sessionId) => {
    setIsLoadingHistory(true);
    try {
      const data = await api.getMessages(sessionId);
      setMessages(data);
    } catch (error) {
      addNotification('Failed to load messages', 'error');
    } finally {
      setIsLoadingHistory(false);
    }
  };

  const handleNewChat = async () => {
    try {
      const newSession = await api.createSession();
      setSessions([newSession, ...sessions]);
      setCurrentSessionId(newSession.id);
      setMessages([]);
    } catch (error) {
      addNotification('Failed to create new chat', 'error');
    }
  };

  const handleDeleteSession = async (sessionId) => {
    try {
      await api.deleteSession(sessionId);
      const updatedSessions = sessions.filter(s => s.id !== sessionId);
      setSessions(updatedSessions);
      if (currentSessionId === sessionId) {
        setCurrentSessionId(updatedSessions.length > 0 ? updatedSessions[0].id : null);
      }
      addNotification('Chat deleted', 'success');
    } catch (error) {
      addNotification('Failed to delete chat', 'error');
    }
  };

  const handleSendMessage = async (text, fileIds) => {
    if (isStreaming) return;

    // Optimistic update for user message
    const userMsg = {
      id: Date.now().toString(),
      role: 'user',
      content: text,
      file_ids: fileIds,
      timestamp: new Date().toISOString()
    };
    
    setMessages(prev => [...prev, userMsg]);
    setAttachments([]); // Clear attachments after sending
    setIsStreaming(true);

    // Placeholder for assistant message that will be updated via stream
    const assistantMsgId = (Date.now() + 1).toString();
    let assistantContent = '';

    await api.sendMessageStream(
      text,
      currentSessionId,
      fileIds,
      (chunk) => {
        assistantContent += chunk.content;
        if (chunk.session_id && !currentSessionId) {
          setCurrentSessionId(chunk.session_id);
          loadSessions(); // Refresh sessions list to show new title
        }
        
        setMessages(prev => {
          const filtered = prev.filter(m => m.id !== assistantMsgId);
          return [...filtered, {
            id: assistantMsgId,
            role: 'assistant',
            content: assistantContent,
            timestamp: new Date().toISOString()
          }];
        });
      },
      () => {
        setIsStreaming(false);
        loadSessions(); // Final refresh to get correct session title and timestamps
      },
      (error) => {
        setIsStreaming(false);
        addNotification('Error sending message', 'error');
      }
    );
  };

  const handleFileUpload = async (file) => {
    try {
      const response = await api.uploadFile(file);
      setAttachments(prev => [...prev, {
        id: response.metadata.file_id,
        name: response.metadata.original_name,
        type: response.metadata.type
      }]);
      addNotification('File uploaded successfully', 'success');
    } catch (error) {
      addNotification('File upload failed', 'error');
    }
  };

  const addNotification = (message, type = 'info') => {
    const id = Date.now();
    setNotifications(prev => [...prev, { id, message, type }]);
  };

  const removeNotification = (id) => {
    setNotifications(prev => prev.filter(n => n.id !== id));
  };

  return (
    <ErrorBoundary>
      <div className="animated-bg">
        <div className="blob" style={{ top: '10%', left: '10%' }}></div>
        <div className="blob" style={{ bottom: '10%', right: '10%', animationDelay: '-5s' }}></div>
        <div className="blob" style={{ top: '50%', left: '50%', transform: 'translate(-50%, -50%)', animationDelay: '-10s' }}></div>
      </div>
      <Layout 
        sessions={sessions}
        currentSessionId={currentSessionId}
        onSessionSelect={setCurrentSessionId}
        onNewChat={handleNewChat}
        onDeleteSession={handleDeleteSession}
      >
        <div className="messages-list">
          {isLoadingHistory ? (
            <>
              <SkeletonLoader />
              <SkeletonLoader />
              <SkeletonLoader />
            </>
          ) : messages.length === 0 ? (
            <div className="empty-state">
              <div className="empty-icon">💬</div>
              <h2>Start a new conversation</h2>
              <p>Ask anything or upload a file to begin.</p>
            </div>
          ) : (
            messages.map((msg) => (
              <Message key={msg.id} message={msg} />
            ))
          )}
          {isStreaming && <TypingIndicator />}
          <div ref={messagesEndRef} />
        </div>
        
        <MessageInput 
          onSend={handleSendMessage}
          onUploadClick={() => setIsUploadModalOpen(true)}
          attachments={attachments}
          onRemoveAttachment={(id) => setAttachments(prev => prev.filter(a => a.id !== id))}
          isStreaming={isStreaming}
        />
        
        <FileUploadModal 
          isOpen={isUploadModalOpen}
          onClose={() => setIsUploadModalOpen(false)}
          onUpload={handleFileUpload}
        />
        
        <NotificationContainer 
          notifications={notifications}
          removeNotification={removeNotification}
        />
      </Layout>
    </ErrorBoundary>
  );
}

export default App;
