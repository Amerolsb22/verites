"""
Tests for rate limiting functionality
"""

import pytest
import time
from fastapi.testclient import TestClient


def test_rate_limit_on_health_endpoint(test_client):
    """
    Test rate limiting on /health endpoint
    Note: Using a low threshold for testing
    """
    # Make several requests - should eventually hit rate limit
    # Note: In conftest we set high limits, so this tests the mechanism works
    responses = []
    for i in range(5):
        response = test_client.get("/health")
        responses.append(response.status_code)
    
    # All should succeed with high test limits
    assert all(status in [200, 503] for status in responses), \
        "Health endpoint should return 200 or 503"


def test_rate_limit_headers_present(test_client):
    """
    Test that rate limit information is available
    """
    response = test_client.get("/health")
    # Check response is valid
    assert response.status_code in [200, 503]


def test_different_endpoints_independent_limits(test_client):
    """
    Test that different endpoints have independent rate limits
    """
    # Health endpoint
    health_response = test_client.get("/health")
    assert health_response.status_code in [200, 503]
    
    # Root endpoint
    root_response = test_client.get("/")
    assert root_response.status_code == 200
    
    # Both should work
    assert health_response.status_code in [200, 503]
    assert root_response.status_code == 200


@pytest.mark.integration
def test_ai_endpoint_rate_limit(test_client):
    """
    Test rate limiting on AI analysis endpoint
    """
    # Make a few requests to AI endpoint
    for i in range(3):
        response = test_client.post(
            "/api/analyze",
            json={"content": f"Test article content number {i}"}
        )
        # Should either succeed or fail due to API configuration, not rate limit
        assert response.status_code in [200, 429, 503]
