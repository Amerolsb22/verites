"""
Veritas AI News Agent & Analytics Platform
Main FastAPI application for news aggregation and AI analysis
"""

import os
import logging
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

# Import routers
from app.routers import article_router, analysis_router, news
from app.core.config import settings

# Import new infrastructure modules
from app.core.logging import setup_logging
from app.core.security import install_secret_redaction_filter
from app.core.rate_limit import limiter, configure_rate_limiting, custom_rate_limit_handler
from app.core.budget import get_budget_tracker

# Ensure logs directory exists
os.makedirs("logs", exist_ok=True)

# Configure logging with rotation and secret redaction
setup_logging()
install_secret_redaction_filter()

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    # Startup
    logger.info("🚀 Starting Veritas AI News Platform v1.0.0...")
    
    # Validate required environment variables
    required_vars = ["NEWS_API_KEY", "OPENAI_API_KEY"]
    missing_vars = [var for var in required_vars if not getattr(settings, var, None)]
    
    if missing_vars:
        logger.error(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        logger.error("Please create a .env file with the required API keys")
    else:
        logger.info("✅ All required environment variables are configured")
    
    # Validate API keys are not placeholders
    if settings.NEWS_API_KEY and "your_newsapi_key_here" in settings.NEWS_API_KEY.lower():
        logger.warning("⚠️ NEWS_API_KEY appears to be a placeholder - please update .env")
    if settings.OPENAI_API_KEY and "your_openai_api_key_here" in settings.OPENAI_API_KEY.lower():
        logger.warning("⚠️ OPENAI_API_KEY appears to be a placeholder - please update .env")
    
    # Initialize budget tracker
    budget_tracker = get_budget_tracker()
    logger.info(f"✅ Budget tracker initialized: {budget_tracker.get_status()}")
    
    logger.info("✅ Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down Veritas AI News Platform...")
    final_budget = get_budget_tracker().get_status()
    logger.info(f"📊 Final budget usage: {final_budget['daily_tokens_used']} tokens used today")

# Create FastAPI app
app = FastAPI(
    title="Veritas AI News Agent & Analytics Platform",
    description="Live news aggregation and AI analytics platform with multi-language support",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
if cors_origins:
    allowed_origins = [origin.strip() for origin in cors_origins.split(",")]
else:
    # Default to localhost for development
    allowed_origins = ["http://localhost:3000", "http://127.0.0.1:3000"]

logger.info(f"🌐 CORS configured for origins: {allowed_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure rate limiting
configure_rate_limiting(app)

# Include routers
app.include_router(article_router.router, prefix="/api", tags=["Articles"])
app.include_router(analysis_router.router, prefix="/api", tags=["Analysis"])
app.include_router(news.router, prefix="/api/news", tags=["News"])

@app.get("/")
async def root():
    """Root endpoint with platform information"""
    return {
        "platform": "Veritas AI News Agent & Analytics Platform",
        "version": "1.0.0",
        "description": "Live news aggregation and AI analytics with multi-language support",
        "status": "active",
        "endpoints": {
            "docs": "/docs",
            "redoc": "/redoc",
            "articles": "/api/articles/",
            "analysis": "/api/articles/analyze",
            "live_news": "/api/news/live",
            "health": "/health"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Check if required environment variables are set
        if not settings.NEWS_API_KEY:
            raise HTTPException(status_code=503, detail="NEWS_API_KEY not configured")
        if not settings.OPENAI_API_KEY:
            raise HTTPException(status_code=503, detail="OPENAI_API_KEY not configured")
        
        return {
            "status": "healthy",
            "timestamp": "2024-01-01T00:00:00Z",
            "services": {
                "news_api": "configured",
                "openai_api": "configured",
                "logging": "active"
def create_error_response(
    status_code: int,
    error: str,
    detail: str,
    code: str = None
) -> JSONResponse:
    """
    Create standardized error response
    
    Args:
        status_code: HTTP status code
        error: Short error message
        detail: Detailed error message
        code: Error code for client handling
        
    Returns:
        JSONResponse with standardized format
    """
    content = {
        "error": error,
        "detail": detail,
    }
    if code:
        content["code"] = code
    
    return JSONResponse(status_code=status_code, content=content)


@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return create_error_response(
        status_code=404,
        error="Endpoint not found",
        detail="The requested endpoint does not exist. See /docs for API documentation.",
        code="NOT_FOUND"
    )


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    logger.error(f"Internal server error on {request.url.path}: {str(exc)}")
    return create_error_response(
        status_code=500,
        error="Internal server error",
        detail="An unexpected error occurred. Please try again later.",
        code="INTERNAL_ERROR"
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    logger.error(f"Internal server error: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": "An unexpected error occurred",
            "support": "Check logs for more details"
        }
    )

if __name__ == "__main__":
    import uvicorn
    
    logger.info("🔥 Starting development server...")
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )