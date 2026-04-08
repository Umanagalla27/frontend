from openai import AsyncOpenAI
import google.generativeai as genai
from mistralai.client import Mistral
from app.config import settings
from typing import List, Dict, Any, AsyncGenerator
import json
import asyncio

class AIService:
    def __init__(self):
        # OpenAI Setup
        self.openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.openai_model = settings.OPENAI_MODEL
        
        # Google Gemini Setup (Free Tier)
        if settings.GOOGLE_API_KEY and settings.GOOGLE_API_KEY != "missing_key":
            genai.configure(api_key=settings.GOOGLE_API_KEY)
            self.gemini_model = genai.GenerativeModel(settings.GEMINI_MODEL)
        else:
            self.gemini_model = None
            
        # Mistral Setup
        if settings.MISTRAL_API_KEY and settings.MISTRAL_API_KEY != "missing_key":
            self.mistral_client = Mistral(api_key=settings.MISTRAL_API_KEY)
            self.mistral_model = settings.MISTRAL_MODEL
        else:
            self.mistral_client = None

    async def process_text_query(self, query: str, chat_history: List[Dict[str, str]] = []) -> AsyncGenerator[str, None]:
        # Priority 1: Mistral AI (if configured)
        if self.mistral_client:
            try:
                messages = []
                for msg in chat_history:
                    messages.append({"role": msg["role"], "content": msg["content"]})
                messages.append({"role": "user", "content": query})
                
                # Mistral SDK doesn't have native async stream in all versions, 
                # but we'll try the standard chat.stream
                stream = await asyncio.to_thread(
                    self.mistral_client.chat.stream,
                    model=self.mistral_model,
                    messages=messages
                )
                
                for chunk in stream:
                    if chunk.data.choices[0].delta.content:
                        yield chunk.data.choices[0].delta.content
                return
            except Exception as e:
                error_msg = str(e)
                yield f"Mistral Error: {error_msg}. Falling back to other models..."

        # Priority 2: Use Gemini for free tier
        if self.gemini_model:
            try:
                # Convert OpenAI-style chat history to Gemini format
                history = []
                for msg in chat_history:
                    role = "user" if msg["role"] == "user" else "model"
                    history.append({"role": role, "parts": [msg["content"]]})
                
                chat = self.gemini_model.start_chat(history=history)
                response = await asyncio.to_thread(chat.send_message, query, stream=True)
                
                for chunk in response:
                    if chunk.text:
                        yield chunk.text
                return # Successfully used Gemini
            except Exception as e:
                error_msg = str(e)
                if "quota" in error_msg.lower():
                    yield "Gemini Error: Free tier quota exceeded. Please wait a minute and try again."
                else:
                    yield f"Gemini Error: {error_msg}. Falling back to OpenAI..."
                # Fall through to OpenAI if Gemini fails (optional)

        # Fallback to OpenAI
        messages = chat_history + [{"role": "user", "content": query}]
        try:
            stream = await self.openai_client.chat.completions.create(
                model=self.openai_model,
                messages=messages,
                stream=True
            )
            
            async for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            error_msg = str(e)
            if "insufficient_quota" in error_msg:
                yield "OpenAI Error: Quota exceeded. No billing setup found. Please add a GOOGLE_API_KEY to your .env file to use the Gemini free tier."
            else:
                yield f"Error: {error_msg}"

    async def process_image(self, prompt: str, base64_image: str) -> AsyncGenerator[str, None]:
        # Priority 1: Mistral AI (Multi-modal)
        if self.mistral_client:
            try:
                messages = [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        ]
                    }
                ]
                stream = await asyncio.to_thread(
                    self.mistral_client.chat.stream,
                    model="pixtral-12b-2409", # Use Mistral's vision model
                    messages=messages
                )
                for chunk in stream:
                    if chunk.data.choices[0].delta.content:
                        yield chunk.data.choices[0].delta.content
                return
            except Exception as e:
                yield f"Mistral Image Error: {str(e)}. Falling back..."

        # Priority 2: Google Gemini (Multi-modal)
        if self.gemini_model:
            try:
                import base64
                image_data = base64.b64decode(base64_image)
                contents = [
                    prompt,
                    {"mime_type": "image/jpeg", "data": image_data}
                ]
                response = await asyncio.to_thread(self.gemini_model.generate_content, contents, stream=True)
                for chunk in response:
                    if chunk.text:
                        yield chunk.text
                return
            except Exception as e:
                yield f"Gemini Image Error: {str(e)}. Falling back..."

        # Fallback: OpenAI
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ]
        
        try:
            stream = await self.openai_client.chat.completions.create(
                model=self.openai_model,
                messages=messages,
                stream=True
            )
            
            async for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            error_msg = str(e)
            if "insufficient_quota" in error_msg:
                yield "OpenAI Error: Quota exceeded. Please use Gemini or Mistral."
            else:
                yield f"Error in processing image: {error_msg}"

    async def process_document(self, query: str, doc_text: str) -> AsyncGenerator[str, None]:
        # Simple RAG-like approach: include doc_text as context
        prompt = f"Context from document:\n{doc_text}\n\nUser query: {query}"
        
        # We can just use process_text_query for this
        async for chunk in self.process_text_query(prompt):
            yield chunk

    def format_response(self, content: str) -> Dict[str, Any]:
        return {
            "content": content,
            "status": "completed"
        }

ai_service = AIService()
