"""
Tests for OpenAI budget enforcement
"""

import pytest
import os
from app.core.budget import get_budget_tracker, enforce_budget
from fastapi import HTTPException


def test_budget_tracker_initialization():
    """
    Test that budget tracker initializes correctly
    """
    tracker = get_budget_tracker()
    status = tracker.get_status()
    
    assert "daily_tokens_used" in status
    assert "daily_token_budget" in status
    assert "percentage_used" in status
    assert status["daily_token_budget"] > 0


def test_budget_check_within_limits():
    """
    Test that requests within budget are allowed
    """
    tracker = get_budget_tracker()
    tracker.daily_tokens = 0  # Reset
    
    allowed, error = tracker.check_budget(requested_tokens=100, num_requests=1)
    
    assert allowed is True
    assert error is None


def test_budget_check_exceeds_daily_limit():
    """
    Test that requests exceeding daily budget are blocked
    """
    tracker = get_budget_tracker()
    # Set tokens close to limit
    tracker.daily_tokens = tracker.daily_token_budget - 50
    
    # Request more than remaining
    allowed, error = tracker.check_budget(requested_tokens=100, num_requests=1)
    
    assert allowed is False
    assert error is not None
    assert "budget exhausted" in error.lower()


def test_budget_check_exceeds_per_request_limit():
    """
    Test that requests exceeding per-request limit are blocked
    """
    tracker = get_budget_tracker()
    tracker.daily_tokens = 0  # Reset
    
    # Request more than per-request maximum
    huge_request = tracker.max_tokens_per_request + 1000
    allowed, error = tracker.check_budget(requested_tokens=huge_request, num_requests=1)
    
    assert allowed is False
    assert error is not None
    assert "per-request limit" in error.lower()


def test_budget_record_usage():
    """
    Test that usage is recorded correctly
    """
    tracker = get_budget_tracker()
    initial_tokens = tracker.daily_tokens
    
    tracker.record_usage(tokens_used=100, num_requests=1)
    
    assert tracker.daily_tokens == initial_tokens + 100
    assert tracker.daily_requests >= 1


def test_enforce_budget_raises_on_exceed():
    """
    Test that enforce_budget raises HTTPException when budget exceeded
    """
    tracker = get_budget_tracker()
    # Exhaust budget
    tracker.daily_tokens = tracker.daily_token_budget
    
    with pytest.raises(HTTPException) as exc_info:
        enforce_budget(requested_tokens=100, num_requests=1)
    
    assert exc_info.value.status_code == 429
    assert "budget" in str(exc_info.value.detail).lower()


def test_budget_status_returns_dict():
    """
    Test that budget status returns proper dictionary
    """
    tracker = get_budget_tracker()
    status = tracker.get_status()
    
    required_fields = [
        "daily_tokens_used",
        "daily_token_budget",
        "daily_tokens_remaining",
        "percentage_used"
    ]
    
    for field in required_fields:
        assert field in status


def test_budget_minute_limit():
    """
    Test per-minute request limiting
    """
    tracker = get_budget_tracker()
    tracker.minute_requests = 0  # Reset
    
    # Make requests up to limit
    for i in range(min(5, tracker.max_requests_per_minute)):
        allowed, error = tracker.check_budget(requested_tokens=10, num_requests=1)
        if allowed:
            tracker.record_usage(tokens_used=10, num_requests=1)
    
    # Should have recorded requests
    assert tracker.minute_requests > 0
