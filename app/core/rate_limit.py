"""
Rate limiting using slowapi
Protects API from abuse and excessive usage
"""

import os
import logging
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request, Response
from typing import Callable

logger = logging.getLogger(__name__)


def get_rate_limit_key(request: Request) -> str:
    """
    Get unique identifier for rate limiting
    Uses IP address by default
    
    Args:
        request: FastAPI request object
        
    Returns:
        Unique key for rate limiting (IP address)
    """
    # In production, you might want to use:
    # - X-Forwarded-For header if behind proxy
    # - User ID if authenticated
    # - API key if using key-based auth
    
    # Check for forwarded IP (common in production behind load balancer)
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        # Take the first IP in the chain
        return forwarded.split(",")[0].strip()
    
    # Fall back to direct connection IP
    return get_remote_address(request)


# Create limiter instance
limiter = Limiter(
    key_func=get_rate_limit_key,
    default_limits=[],  # No default limits, apply per-route
    storage_uri="memory://",  # In-memory storage for Phase 1
    # For production with multiple workers, use Redis:
    # storage_uri="redis://localhost:6379"
)


def get_default_rate_limit() -> str:
    """
    Get default rate limit from environment
    
    Returns:
        Rate limit string (e.g., "100/minute")
    """
    return os.getenv("RATE_LIMIT_DEFAULT", "100/minute")


def get_ai_rate_limit() -> str:
    """
    Get AI endpoint rate limit from environment
    More restrictive due to cost/resource usage
    
    Returns:
        Rate limit string (e.g., "20/minute")
    """
    return os.getenv("RATE_LIMIT_AI", "20/minute")


def custom_rate_limit_handler(request: Request, exc: RateLimitExceeded) -> Response:
    """
    Custom handler for rate limit exceeded errors
    Returns consistent error format
    
    Args:
        request: FastAPI request object
        exc: RateLimitExceeded exception
        
    Returns:
        JSON response with 429 status
    """
    from fastapi.responses import JSONResponse
    
    # Extract rate limit info
    retry_after = getattr(exc, 'retry_after', 60)
    
    logger.warning(
        f"⚠️ Rate limit exceeded for {get_rate_limit_key(request)} "
        f"on {request.url.path}"
    )
    
    return JSONResponse(
        status_code=429,
        content={
            "error": "Rate limit exceeded",
            "detail": f"Too many requests. Please try again in {retry_after} seconds.",
            "code": "RATE_LIMIT_EXCEEDED",
            "retry_after": retry_after
        },
        headers={
            "Retry-After": str(retry_after)
        }
    )


def configure_rate_limiting(app):
    """
    Configure rate limiting for FastAPI app
    
    Args:
        app: FastAPI application instance
    """
    # Add limiter to app state
    app.state.limiter = limiter
    
    # Add custom exception handler
    app.add_exception_handler(RateLimitExceeded, custom_rate_limit_handler)
    
    logger.info(
        f"✅ Rate limiting configured: "
        f"default={get_default_rate_limit()}, "
        f"ai={get_ai_rate_limit()}"
    )
