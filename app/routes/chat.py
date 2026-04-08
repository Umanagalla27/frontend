import json
import asyncio
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from app.models.chat import ChatRequest, Message
from app.services.ai_service import ai_service
from app.services.document_processor import document_processor
from app.services.media_processor import media_processor
from app.services.session_manager import session_manager
from app.utils.file_handler import FileHandler
from typing import List, Optional

router = APIRouter(prefix="/api/chat", tags=["Chat"])

@router.post("")
async def chat_endpoint(request: ChatRequest):
    session_id = request.session_id
    if not session_id:
        session = session_manager.create_session()
        session_id = session.id
        
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    # Store user message
    user_message = session_manager.add_message(
        session_id=session_id,
        role='user',
        content=request.query,
        file_ids=request.file_ids
    )
    
    # Process files if any
    processed_content = []
    for file_id in request.file_ids:
        file_path = FileHandler.get_file_path(file_id)
        if not file_path:
            continue
            
        ext = file_path.split('.')[-1].lower()
        
        if ext in ['pdf', 'docx', 'txt']:
            text = document_processor.extract_text(file_path)
            processed_content.append({"type": "text", "content": text})
        elif ext in ['jpg', 'jpeg', 'png']:
            base64_image = media_processor.encode_image(file_path)
            processed_content.append({"type": "image", "content": base64_image})
        elif ext in ['mp4', 'mov']:
            frames = media_processor.extract_video_frames(file_path)
            processed_content.append({"type": "video", "content": frames})
            
    async def event_generator():
        # Prepare context
        chat_history = []
        for msg in session.messages[:-1]: # Exclude the current user message
            chat_history.append({"role": msg.role, "content": msg.content})
            
        full_response = ""
        
        # Handle different content types
        if not processed_content:
            # Standard text query
            async for chunk in ai_service.process_text_query(request.query, chat_history):
                full_response += chunk
                yield f"data: {json.dumps({'content': chunk, 'session_id': session_id})}\n\n"
        else:
            # Multi-modal query
            # For simplicity, we'll combine all content for now
            # In a more advanced implementation, we'd handle each type specifically
            for item in processed_content:
                if item["type"] == "text":
                    async for chunk in ai_service.process_document(request.query, item["content"]):
                        full_response += chunk
                        yield f"data: {json.dumps({'content': chunk, 'session_id': session_id})}\n\n"
                elif item["type"] == "image":
                    async for chunk in ai_service.process_image(request.query, item["content"]):
                        full_response += chunk
                        yield f"data: {json.dumps({'content': chunk, 'session_id': session_id})}\n\n"
                elif item["type"] == "video":
                    # For video, we analyze the first frame or combine frames
                    # Simple version: analyze first frame
                    if item["content"]:
                        async for chunk in ai_service.process_image(request.query, item["content"][0]):
                            full_response += chunk
                            yield f"data: {json.dumps({'content': chunk, 'session_id': session_id})}\n\n"
        
        # Store assistant message
        session_manager.add_message(
            session_id=session_id,
            role='assistant',
            content=full_response
        )
        
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
