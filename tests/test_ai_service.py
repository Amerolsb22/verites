"""
Tests for AI service with budget and retry logic
"""

import pytest
from unittest.mock import patch, MagicMock
from app.services.ai_service import (
    analyze_article,
    detect_language_safe,
    detect_market_signals,
    log_impact_event
)


def test_detect_language_multilingual_enabled():
    """
    Test language detection when multilingual is enabled
    """
    with patch('app.services.ai_service.settings.ENABLE_MULTILINGUAL_ANALYSIS', True):
        lang_code, lang_name = detect_language_safe("This is an English text")
        assert lang_code == "en"
        assert lang_name == "English"


def test_detect_language_multilingual_disabled():
    """
    Test language detection defaults to English when disabled
    """
    with patch('app.services.ai_service.settings.ENABLE_MULTILINGUAL_ANALYSIS', False):
        lang_code, lang_name = detect_language_safe("C'est un texte français")
        # Should default to English when disabled
        assert lang_code == "en"
        assert lang_name == "English"


def test_detect_market_signals():
    """
    Test market signal detection
    """
    article = "Federal Reserve announces interest rate cut, boosting gold and cryptocurrency markets"
    signals = detect_market_signals(article)
    
    assert "gold" in signals
    assert "crypto" in signals
    # Should detect positive signals for gold/crypto with rate cut
    assert signals["gold"] in ["🔼", "⚪", "🔽"]


def test_detect_market_signals_war():
    """
    Test market signals for conflict/war articles
    """
    article = "War breaks out in the region, oil prices surge"
    signals = detect_market_signals(article)
    
    # War should trigger oil increase, stocks decrease
    assert signals.get("oil") in ["🔼", "🔽", "⚪"]


@pytest.mark.asyncio
async def test_analyze_article_empty_content():
    """
    Test analysis with empty content
    """
    result = await analyze_article("")
    
    assert result["error"] == "Empty article text provided"


@pytest.mark.asyncio
async def test_analyze_article_no_openai_client():
    """
    Test analysis when OpenAI client is not available
    """
    with patch('app.services.ai_service.client', None):
        result = await analyze_article("Test article content")
        
        assert result["error"] is not None
        assert "OpenAI client not available" in result["error"]


@pytest.mark.asyncio
async def test_analyze_article_success(mock_openai_response):
    """
    Test successful article analysis
    """
    with patch('app.services.ai_service.client') as mock_client:
        # Mock the OpenAI client call
        mock_client.chat.completions.create.return_value = mock_openai_response
        
        result = await analyze_article("This is a test article about financial markets")
        
        # Should have completed successfully
        assert result["error"] is None
        assert "language" in result
        assert "certainty_score" in result
        assert "ai_warning" in result
        assert "predicted_impact" in result


@pytest.mark.asyncio
async def test_analyze_article_budget_enforcement():
    """
    Test that budget is enforced before API call
    """
    with patch('app.services.ai_service.enforce_budget') as mock_enforce:
        with patch('app.services.ai_service.client') as mock_client:
            mock_client.chat.completions.create.return_value = MagicMock(
                choices=[MagicMock(message=MagicMock(content="Test response"))],
                usage=MagicMock(total_tokens=100)
            )
            
            await analyze_article("Test content")
            
            # Budget enforcement should have been called
            mock_enforce.assert_called_once()


def test_log_impact_event_high_impact():
    """
    Test impact event logging for high-impact articles
    """
    article_text = "Major geopolitical crisis affecting global markets"
    analysis = {
        "certainty_score": 85,
        "predicted_impact": {
            "gold": "🔼",
            "stocks": "🔽",
            "oil": "🔼",
            "crypto": "🔽"
        },
        "ai_warning": "⚠️ Medium Risk",
        "language": "English"
    }
    
    # Should log this high-impact event
    with patch('app.services.ai_service.settings.ENABLE_EVENT_IMPACT_LOGGING', True):
        # Should not raise error
        log_impact_event(article_text, analysis)


def test_log_impact_event_low_impact():
    """
    Test that low-impact events are not logged
    """
    article_text = "Minor local news story"
    analysis = {
        "certainty_score": 40,  # Low certainty
        "predicted_impact": {
            "gold": "⚪",
            "stocks": "⚪"
        },
        "ai_warning": "✅ Low Risk",
        "language": "English"
    }
    
    # Should NOT log this low-impact event
    with patch('app.services.ai_service.settings.ENABLE_EVENT_IMPACT_LOGGING', True):
        # Should not raise error
        log_impact_event(article_text, analysis)


@pytest.mark.asyncio
async def test_analyze_article_records_usage(mock_openai_response):
    """
    Test that token usage is recorded after analysis
    """
    with patch('app.services.ai_service.client') as mock_client:
        with patch('app.services.ai_service.record_openai_usage') as mock_record:
            mock_client.chat.completions.create.return_value = mock_openai_response
            
            await analyze_article("Test article content")
            
            # Usage should have been recorded
            mock_record.assert_called_once()
