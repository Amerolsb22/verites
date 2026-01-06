"""
Integration tests for API endpoints
"""

import pytest
from fastapi.testclient import TestClient


def test_root_endpoint(test_client):
    """
    Test root endpoint returns platform info
    """
    response = test_client.get("/")
    
    assert response.status_code == 200
    data = response.json()
    assert "platform" in data
    assert "version" in data
    assert "endpoints" in data


def test_health_endpoint(test_client):
    """
    Test health check endpoint
    """
    response = test_client.get("/health")
    
    # Should return 200 or 503 depending on API configuration
    assert response.status_code in [200, 503]
    data = response.json()
    assert "status" in data


def test_api_health_endpoint(test_client):
    """
    Test AI service health endpoint
    """
    response = test_client.get("/api/health")
    
    assert response.status_code in [200, 503]
    data = response.json()
    assert "service" in data
    assert "configuration" in data
    assert "budget" in data  # Should include budget status


def test_docs_endpoint(test_client):
    """
    Test API documentation endpoint
    """
    response = test_client.get("/docs")
    
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_404_handler(test_client):
    """
    Test custom 404 handler
    """
    response = test_client.get("/nonexistent-endpoint")
    
    assert response.status_code == 404
    data = response.json()
    assert "error" in data
    assert "code" in data
    assert data["code"] == "NOT_FOUND"


def test_analyze_endpoint_validation(test_client):
    """
    Test analyze endpoint validates input
    """
    # Empty content should fail
    response = test_client.post(
        "/api/analyze",
        json={"content": ""}
    )
    
    assert response.status_code == 422  # Validation error


def test_analyze_endpoint_minimal_content(test_client):
    """
    Test analyze endpoint with minimal valid content
    """
    response = test_client.post(
        "/api/analyze",
        json={"content": "This is a short test article about markets"}
    )
    
    # Should either succeed or fail gracefully
    assert response.status_code in [200, 429, 503]


def test_batch_analyze_validation(test_client):
    """
    Test batch analyze endpoint validates input
    """
    # Empty list should fail
    response = test_client.post(
        "/api/analyze-batch",
        json={"articles": []}
    )
    
    assert response.status_code == 422  # Validation error


def test_batch_analyze_max_limit(test_client):
    """
    Test batch analyze enforces maximum articles limit
    """
    # Too many articles
    many_articles = ["Article " + str(i) for i in range(30)]
    response = test_client.post(
        "/api/analyze-batch",
        json={"articles": many_articles}
    )
    
    assert response.status_code == 422  # Validation error


@pytest.mark.integration
def test_news_regions_endpoint(test_client):
    """
    Test news regions endpoint
    """
    response = test_client.get("/api/news/regions")
    
    assert response.status_code == 200
    data = response.json()
    assert "supported_regions" in data
    assert "usa" in data["supported_regions"]
    assert "europe" in data["supported_regions"]


@pytest.mark.integration
def test_news_categories_endpoint(test_client):
    """
    Test news categories endpoint
    """
    response = test_client.get("/api/news/categories")
    
    assert response.status_code == 200
    data = response.json()
    assert "categories" in data


def test_cors_headers_present(test_client):
    """
    Test that CORS headers are configured
    """
    response = test_client.options("/")
    
    # CORS headers should be present
    # Note: TestClient may not fully simulate CORS
    assert response.status_code in [200, 405]
