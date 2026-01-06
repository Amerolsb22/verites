"""
Tests for news service with retry logic
"""

import pytest
import respx
import httpx
from unittest.mock import patch
from app.services.news_service import (
    fetch_latest_articles_by_region,
    validate_api_key,
    build_news_params
)


def test_validate_api_key_with_valid_key():
    """
    Test API key validation with valid key
    """
    with patch('app.services.news_service.settings.NEWS_API_KEY', 'valid_key_123'):
        assert validate_api_key() is True


def test_validate_api_key_with_placeholder():
    """
    Test API key validation rejects placeholder
    """
    with patch('app.services.news_service.settings.NEWS_API_KEY', 'your_newsapi_key_here'):
        assert validate_api_key() is False


def test_build_news_params_usa():
    """
    Test building news parameters for USA region
    """
    params = build_news_params(region="usa", page_size=10)
    
    assert "apiKey" in params
    assert params["country"] == "us"
    assert params["language"] == "en"
    assert params["pageSize"] == 10


def test_build_news_params_global():
    """
    Test building news parameters for global region
    """
    params = build_news_params(region="global", page_size=5)
    
    assert "apiKey" in params
    assert params.get("country") is None  # Global has no country filter
    assert params["pageSize"] == 5


@pytest.mark.asyncio
@respx.mock
async def test_fetch_articles_success(mock_newsapi_response):
    """
    Test successful article fetching with mock
    """
    # Mock NewsAPI endpoint
    route = respx.get("https://newsapi.org/v2/top-headlines").mock(
        return_value=httpx.Response(200, json=mock_newsapi_response)
    )
    
    # Fetch articles
    articles = await fetch_latest_articles_by_region(
        region="usa",
        include_ai_analysis=False,
        page_size=2
    )
    
    assert len(articles) == 2
    assert articles[0]["title"] == "Test Article 1"
    assert route.called


@pytest.mark.asyncio
@respx.mock
async def test_fetch_articles_rate_limit_429(mock_newsapi_response):
    """
    Test handling of 429 rate limit from NewsAPI
    """
    # Mock 429 response
    error_response = {
        "status": "error",
        "code": "rateLimited",
        "message": "You have made too many requests recently"
    }
    
    route = respx.get("https://newsapi.org/v2/top-headlines").mock(
        return_value=httpx.Response(429, json=error_response)
    )
    
    # Should retry and eventually return error
    articles = await fetch_latest_articles_by_region(
        region="usa",
        include_ai_analysis=False,
        page_size=2
    )
    
    # Should return error response
    assert len(articles) > 0
    assert articles[0].get("error") is not None


@pytest.mark.asyncio
@respx.mock
async def test_fetch_articles_network_error():
    """
    Test handling of network errors with retry
    """
    # Mock network error
    route = respx.get("https://newsapi.org/v2/top-headlines").mock(
        side_effect=httpx.ConnectError("Connection failed")
    )
    
    # Should retry and return error
    articles = await fetch_latest_articles_by_region(
        region="usa",
        include_ai_analysis=False,
        page_size=2
    )
    
    # Should return error response
    assert len(articles) > 0
    assert articles[0].get("error") is not None


@pytest.mark.asyncio
async def test_fetch_articles_invalid_api_key():
    """
    Test fetch with invalid API key
    """
    with patch('app.services.news_service.validate_api_key', return_value=False):
        articles = await fetch_latest_articles_by_region(
            region="usa",
            include_ai_analysis=False,
            page_size=2
        )
        
        assert len(articles) == 1
        assert articles[0]["error"] == "News API not configured"
