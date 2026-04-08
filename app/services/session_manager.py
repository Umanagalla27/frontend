import uuid
from datetime import datetime
from typing import List, Dict, Optional, Any
from app.models.chat import Session, Message

class SessionManager:
    def __init__(self):
        # In-memory session store
        self.sessions: Dict[str, Session] = {}

    def create_session(self, title: str = "New Chat") -> Session:
        session_id = str(uuid.uuid4())
        session = Session(id=session_id, title=title)
        self.sessions[session_id] = session
        return session

    def get_session(self, session_id: str) -> Optional[Session]:
        return self.sessions.get(session_id)

    def list_sessions(self) -> List[Session]:
        # Sort sessions by updated_at in descending order
        return sorted(self.sessions.values(), key=lambda s: s.updated_at, reverse=True)

    def delete_session(self, session_id: str) -> bool:
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False

    def add_message(self, session_id: str, role: str, content: str, file_ids: List[str] = []) -> Optional[Message]:
        session = self.get_session(session_id)
        if not session:
            # If session doesn't exist, create it (optional behavior)
            session = self.create_session()
            session_id = session.id
            
        message = Message(role=role, content=content, file_ids=file_ids)
        session.messages.append(message)
        session.updated_at = datetime.now()
        
        # If this is the first user message, update the title
        if role == 'user' and (session.title == "New Chat" or not session.title):
            session.title = content[:30] + ("..." if len(content) > 30 else "")
            
        return message

    def get_messages(self, session_id: str) -> List[Message]:
        session = self.get_session(session_id)
        return session.messages if session else []

session_manager = SessionManager()
