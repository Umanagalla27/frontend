from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uuid

class MessageBase(BaseModel):
    role: str # 'user' or 'assistant'
    content: str
    file_ids: Optional[List[str]] = []

class MessageCreate(MessageBase):
    pass

class Message(MessageBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.now)

class SessionBase(BaseModel):
    title: str

class SessionCreate(SessionBase):
    pass

class Session(SessionBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    messages: List[Message] = []

class ChatRequest(BaseModel):
    session_id: Optional[str] = None
    query: str
    file_ids: Optional[List[str]] = []
    stream: bool = True
