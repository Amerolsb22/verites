"""
OpenAI cost controls and budget enforcement
Tracks token usage and request counts to prevent cost overruns
"""

import os
import logging
from datetime import datetime, timedelta
from typing import Optional
from fastapi import HTTPException

logger = logging.getLogger(__name__)


class BudgetTracker:
    """
    In-memory budget tracker for OpenAI API usage
    For Phase 1, uses simple in-memory counters
    For production, consider Redis or database
    """
    
    def __init__(self):
        self.daily_tokens = 0
        self.daily_requests = 0
        self.minute_requests = 0
        self.last_daily_reset = datetime.utcnow()
        self.last_minute_reset = datetime.utcnow()
        
        # Load limits from environment
        self.daily_token_budget = int(os.getenv("OPENAI_DAILY_TOKEN_BUDGET", "200000"))
        self.max_tokens_per_request = int(os.getenv("OPENAI_MAX_TOKENS_PER_REQUEST", "2000"))
        self.max_requests_per_minute = int(os.getenv("OPENAI_MAX_REQUESTS_PER_MINUTE", "60"))
        
        logger.info(
            f"✅ Budget tracker initialized: "
            f"daily_tokens={self.daily_token_budget}, "
            f"max_per_request={self.max_tokens_per_request}, "
            f"max_per_minute={self.max_requests_per_minute}"
        )
    
    def _reset_if_needed(self):
        """Reset counters if time periods have elapsed"""
        now = datetime.utcnow()
        
        # Reset daily counters at midnight UTC
        if now.date() > self.last_daily_reset.date():
            logger.info(f"🔄 Resetting daily budget counters (used {self.daily_tokens} tokens today)")
            self.daily_tokens = 0
            self.daily_requests = 0
            self.last_daily_reset = now
        
        # Reset minute counter
        if now - self.last_minute_reset > timedelta(minutes=1):
            self.minute_requests = 0
            self.last_minute_reset = now
    
    def check_budget(self, requested_tokens: int, num_requests: int = 1) -> tuple[bool, Optional[str]]:
        """
        Check if request is within budget
        
        Args:
            requested_tokens: Number of tokens requested
            num_requests: Number of API requests (for batch operations)
            
        Returns:
            Tuple of (allowed, error_message)
        """
        self._reset_if_needed()
        
        # Check per-request token limit
        if requested_tokens > self.max_tokens_per_request:
            return False, (
                f"Requested {requested_tokens} tokens exceeds per-request limit "
                f"of {self.max_tokens_per_request}"
            )
        
        # Check daily token budget
        if self.daily_tokens + requested_tokens > self.daily_token_budget:
            remaining = max(0, self.daily_token_budget - self.daily_tokens)
            return False, (
                f"Daily token budget exhausted. "
                f"Used {self.daily_tokens}/{self.daily_token_budget} tokens today. "
                f"Remaining: {remaining}. Resets at midnight UTC."
            )
        
        # Check per-minute request limit
        if self.minute_requests + num_requests > self.max_requests_per_minute:
            return False, (
                f"Request rate limit exceeded. "
                f"Maximum {self.max_requests_per_minute} requests per minute. "
                f"Please wait and try again."
            )
        
        return True, None
    
    def record_usage(self, tokens_used: int, num_requests: int = 1):
        """
        Record token usage after successful API call
        
        Args:
            tokens_used: Number of tokens used
            num_requests: Number of requests made
        """
        self._reset_if_needed()
        
        self.daily_tokens += tokens_used
        self.daily_requests += num_requests
        self.minute_requests += num_requests
        
        logger.debug(
            f"📊 Budget usage: {self.daily_tokens}/{self.daily_token_budget} tokens, "
            f"{self.daily_requests} requests today, "
            f"{self.minute_requests} requests this minute"
        )
    
    def get_status(self) -> dict:
        """
        Get current budget status
        
        Returns:
            Dictionary with budget information
        """
        self._reset_if_needed()
        
        return {
            "daily_tokens_used": self.daily_tokens,
            "daily_token_budget": self.daily_token_budget,
            "daily_tokens_remaining": max(0, self.daily_token_budget - self.daily_tokens),
            "daily_requests": self.daily_requests,
            "minute_requests": self.minute_requests,
            "max_requests_per_minute": self.max_requests_per_minute,
            "max_tokens_per_request": self.max_tokens_per_request,
            "last_reset": self.last_daily_reset.isoformat(),
            "percentage_used": round(
                (self.daily_tokens / self.daily_token_budget * 100) if self.daily_token_budget > 0 else 0,
                2
            )
        }


# Global budget tracker instance
_budget_tracker: Optional[BudgetTracker] = None


def get_budget_tracker() -> BudgetTracker:
    """
    Get or create global budget tracker instance
    
    Returns:
        BudgetTracker instance
    """
    global _budget_tracker
    if _budget_tracker is None:
        _budget_tracker = BudgetTracker()
    return _budget_tracker


def enforce_budget(requested_tokens: int, num_requests: int = 1):
    """
    Enforce budget limits before making OpenAI API call
    Raises HTTPException if budget exceeded
    
    Args:
        requested_tokens: Number of tokens to request
        num_requests: Number of API requests (for batch)
        
    Raises:
        HTTPException: 429 if budget exceeded
    """
    tracker = get_budget_tracker()
    allowed, error_message = tracker.check_budget(requested_tokens, num_requests)
    
    if not allowed:
        logger.warning(f"⚠️ Budget limit reached: {error_message}")
        raise HTTPException(
            status_code=429,
            detail={
                "error": "Budget limit exceeded",
                "detail": error_message,
                "code": "OPENAI_BUDGET_EXCEEDED",
                "budget_status": tracker.get_status()
            }
        )


def record_openai_usage(tokens_used: int, num_requests: int = 1):
    """
    Record OpenAI API usage after successful call
    
    Args:
        tokens_used: Number of tokens used
        num_requests: Number of requests made
    """
    tracker = get_budget_tracker()
    tracker.record_usage(tokens_used, num_requests)
