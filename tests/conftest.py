"""
Pytest configuration and fixtures
"""

import os
import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock

# Set test environment variables before importing app
os.environ["NEWS_API_KEY"] = "test_news_api_key_123456789"
os.environ["OPENAI_API_KEY"] = "sk-test_openai_key_123456789"
os.environ["MODEL_NAME"] = "gpt-4o"
os.environ["MAX_TOKENS"] = "500"
os.environ["TEMPERATURE"] = "0.3"
os.environ["RATE_LIMIT_DEFAULT"] = "1000/minute"  # High limit for tests
os.environ["RATE_LIMIT_AI"] = "100/minute"  # High limit for tests
os.environ["OPENAI_DAILY_TOKEN_BUDGET"] = "1000000"  # High budget for tests
os.environ["OPENAI_MAX_TOKENS_PER_REQUEST"] = "2000"
os.environ["OPENAI_MAX_REQUESTS_PER_MINUTE"] = "1000"
os.environ["NEWS_CACHE_TTL_SECONDS"] = "0"  # Disable caching for tests
os.environ["LOG_LEVEL"] = "ERROR"  # Reduce test noise


@pytest.fixture(scope="session")
def test_client():
    """
    FastAPI test client
    """
    from app.main import app
    client = TestClient(app)
    return client


@pytest.fixture
def mock_newsapi_response():
    """
    Mock NewsAPI response
    """
    return {
        "status": "ok",
        "totalResults": 2,
        "articles": [
            {
                "source": {"id": "cnn", "name": "CNN"},
                "author": "John Doe",
                "title": "Test Article 1",
                "description": "This is a test article about markets",
                "url": "https://example.com/article1",
                "urlToImage": "https://example.com/image1.jpg",
                "publishedAt": "2026-01-07T10:00:00Z",
                "content": "Full content of test article 1"
            },
            {
                "source": {"id": "bbc", "name": "BBC"},
                "author": "Jane Smith",
                "title": "Test Article 2",
                "description": "Another test article",
                "url": "https://example.com/article2",
                "urlToImage": "https://example.com/image2.jpg",
                "publishedAt": "2026-01-07T11:00:00Z",
                "content": "Full content of test article 2"
            }
        ]
    }


@pytest.fixture
def mock_openai_response():
    """
    Mock OpenAI API response
    """
    mock_response = MagicMock()
    mock_response.choices = [
        MagicMock(
            message=MagicMock(
                content="This article appears credible and fact-based. "
                        "Market impact: moderate positive for stocks. "
                        "Geopolitical significance: low."
            )
        )
    ]
    mock_response.usage = MagicMock(total_tokens=150)
    return mock_response


@pytest.fixture(autouse=True)
def reset_budget_tracker():
    """
    Reset budget tracker before each test
    """
    from app.core.budget import get_budget_tracker
    tracker = get_budget_tracker()
    tracker.daily_tokens = 0
    tracker.daily_requests = 0
    tracker.minute_requests = 0
    yield
    # Cleanup after test
    tracker.daily_tokens = 0
    tracker.daily_requests = 0
    tracker.minute_requests = 0
