from fastapi import APIRouter, HTTPException, Request
from app.services.session_manager import session_manager
from app.models.chat import Session, Message, SessionCreate
from typing import List

router = APIRouter(prefix="/api/sessions", tags=["Sessions"])

@router.get("", response_model=List[Session])
async def list_sessions():
    return session_manager.list_sessions()

@router.post("", response_model=Session)
async def create_session(request: SessionCreate):
    return session_manager.create_session(title=request.title)

@router.get("/{session_id}", response_model=Session)
async def get_session(session_id: str):
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session

@router.get("/{session_id}/messages", response_model=List[Message])
async def get_messages(session_id: str):
    messages = session_manager.get_messages(session_id)
    if not messages and not session_manager.get_session(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    return messages

@router.delete("/{session_id}")
async def delete_session(session_id: str):
    success = session_manager.delete_session(session_id)
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"status": "success", "message": "Session deleted successfully"}
