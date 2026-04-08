import logging
import sys
import os

# Add the project root to sys.path to allow absolute imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.routes import upload, chat, sessions
from app.config import settings
from app.middleware.rate_limiter import RateLimitMiddleware

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title=settings.APP_NAME)

# Check for API Keys
if settings.MISTRAL_API_KEY != "missing_key":
    mistral_prefix = settings.MISTRAL_API_KEY[:7] if settings.MISTRAL_API_KEY else "None"
    logger.info(f"✅ Mistral AI is configured with prefix: {mistral_prefix}...")
elif settings.GOOGLE_API_KEY != "missing_key":
    google_prefix = settings.GOOGLE_API_KEY[:7] if settings.GOOGLE_API_KEY else "None"
    logger.info(f"✅ Google Gemini (Free Tier) is configured with prefix: {google_prefix}...")
elif settings.OPENAI_API_KEY != "missing_key":
    logger.info("✅ OpenAI is configured.")
else:
    logger.warning("⚠️ No API keys found! AI features will not work until you add a GOOGLE_API_KEY or OPENAI_API_KEY to your .env file.")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For production, specify origins like ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting
app.add_middleware(RateLimitMiddleware, requests_per_minute=60)

# Include routers
app.include_router(upload.router)
app.include_router(chat.router)
app.include_router(sessions.router)

@app.get("/")
def read_root():
    return {"message": f"Welcome to {settings.APP_NAME}", "version": "1.0.0"}

# Global exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.error(f"HTTP error: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"status": "error", "message": exc.detail}
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Internal server error: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"status": "error", "message": "An unexpected error occurred. Please try again later."}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
