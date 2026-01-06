"""
Retry logic with exponential backoff for external API calls
Uses tenacity library for robust retry handling
"""

import logging
from functools import wraps
from typing import Callable, Any
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log,
    RetryError
)
import requests
from openai import (
    APIError,
    APIConnectionError,
    RateLimitError,
    APITimeoutError
)

logger = logging.getLogger(__name__)


def is_retryable_status(exception: Exception) -> bool:
    """
    Check if exception is retryable based on HTTP status
    
    Args:
        exception: Exception to check
        
    Returns:
        True if should retry, False otherwise
    """
    # Handle requests library exceptions
    if isinstance(exception, requests.exceptions.RequestException):
        if hasattr(exception, 'response') and exception.response is not None:
            status_code = exception.response.status_code
            # Retry on 429 (rate limit), 500, 502, 503, 504
            return status_code in [429, 500, 502, 503, 504]
        # Retry on connection errors, timeouts
        return isinstance(exception, (
            requests.exceptions.ConnectionError,
            requests.exceptions.Timeout
        ))
    
    # Handle OpenAI exceptions
    if isinstance(exception, (
        RateLimitError,
        APIConnectionError,
        APITimeoutError,
        APIError
    )):
        return True
    
    return False


def retry_external(
    max_attempts: int = 3,
    min_wait: int = 1,
    max_wait: int = 10,
    exponential_base: int = 2
):
    """
    Decorator for retrying external API calls with exponential backoff
    
    Args:
        max_attempts: Maximum number of retry attempts
        min_wait: Minimum wait time between retries (seconds)
        max_wait: Maximum wait time between retries (seconds)
        exponential_base: Base for exponential backoff
        
    Returns:
        Decorator function
    
    Example:
        @retry_external(max_attempts=5)
        async def fetch_news():
            response = requests.get(url)
            return response.json()
    """
    def decorator(func: Callable) -> Callable:
        @retry(
            stop=stop_after_attempt(max_attempts),
            wait=wait_exponential(
                multiplier=min_wait,
                max=max_wait,
                exp_base=exponential_base
            ),
            retry=retry_if_exception_type((
                requests.exceptions.RequestException,
                RateLimitError,
                APIConnectionError,
                APITimeoutError,
                APIError
            )),
            before_sleep=before_sleep_log(logger, logging.WARNING),
            reraise=True
        )
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except RetryError as e:
                # Log final failure
                logger.error(f"❌ {func.__name__} failed after {max_attempts} attempts: {e}")
                raise e.last_attempt.exception()
        
        @retry(
            stop=stop_after_attempt(max_attempts),
            wait=wait_exponential(
                multiplier=min_wait,
                max=max_wait,
                exp_base=exponential_base
            ),
            retry=retry_if_exception_type((
                requests.exceptions.RequestException,
                RateLimitError,
                APIConnectionError,
                APITimeoutError,
                APIError
            )),
            before_sleep=before_sleep_log(logger, logging.WARNING),
            reraise=True
        )
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except RetryError as e:
                # Log final failure
                logger.error(f"❌ {func.__name__} failed after {max_attempts} attempts: {e}")
                raise e.last_attempt.exception()
        
        # Return appropriate wrapper based on function type
        import asyncio
        import inspect
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


# Pre-configured retry decorators for common scenarios
retry_api_call = retry_external(max_attempts=3, min_wait=1, max_wait=10)
retry_ai_call = retry_external(max_attempts=5, min_wait=2, max_wait=30)
