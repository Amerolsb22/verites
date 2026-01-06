import requests
import logging
import os
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from functools import lru_cache
from app.core.config import settings
from app.services.ai_service import analyze_article
from app.core.retry import retry_api_call

# Configure logger
logger = logging.getLogger(__name__)

# Regional keywords and sources for better news targeting
REGIONAL_CONFIG = {
    "usa": {
        "keywords": ["United States", "USA", "America", "US", "Washington", "Congress", "Senate"],
        "domains": ["cnn.com", "foxnews.com", "nytimes.com", "washingtonpost.com", "reuters.com"],
        "language": "en",
        "country": "us"
    },
    "europe": {
        "keywords": ["Europe", "EU", "European Union", "Brussels", "London", "Paris", "Berlin"],
        "domains": ["bbc.com", "reuters.com", "euronews.com", "theguardian.com"],
        "language": "en",
        "country": "gb"
    },
    "mena": {
        "keywords": ["Middle East", "MENA", "UAE", "Lebanon", "Egypt", "Saudi Arabia", "Iran", "Israel", "Palestine"],
        "domains": ["aljazeera.com", "arabnews.com", "gulfnews.com"],
        "language": "en",
        "country": "ae"
    },
    "asia": {
        "keywords": ["China", "Japan", "India", "Asia", "Singapore", "South Korea", "Taiwan", "ASEAN"],
        "domains": ["reuters.com", "scmp.com", "japantimes.co.jp", "thehindu.com"],
        "language": "en",
        "country": "sg"
    },
    "global": {
        "keywords": ["world", "international", "global", "economy", "climate", "technology"],
        "domains": ["reuters.com", "bbc.com", "ap.org", "bloomberg.com"],
        "language": "en",
        "country": None
    }
}

# News categories for more targeted searches
NEWS_CATEGORIES = [
    "general", "business", "entertainment", "health",
    "science", "sports", "technology"
]


def validate_api_key() -> bool:
    """Validate that NEWS_API_KEY is configured"""
    if not settings.NEWS_API_KEY or settings.NEWS_API_KEY == "your_newsapi_key_here":
        logger.error("❌ NEWS_API_KEY not configured or using placeholder value")
        return False
    return True


def build_news_params(
    region: str = "global",
    category: Optional[str] = None,
    page_size: int = 10,
    hours_back: int = 24
) -> Dict[str, Any]:
    """Build optimized parameters for NewsAPI request"""
    
    region_config = REGIONAL_CONFIG.get(region.lower(), REGIONAL_CONFIG["global"])
    from_date = (datetime.utcnow() - timedelta(hours=hours_back)).strftime("%Y-%m-%dT%H:%M:%S")
    
    # Base parameters
    params = {
        "apiKey": settings.NEWS_API_KEY,
        "from": from_date,
        "sortBy": "publishedAt",
        "language": region_config["language"],
        "pageSize": min(page_size, 100),  # API limit is 100
        "page": 1
    }
    
    # Add country filter if specified
    if region_config["country"]:
        params["country"] = region_config["country"]
    
    # Add category if specified
    if category and category in NEWS_CATEGORIES:
        params["category"] = category
    
    # Build search query with regional keywords
    if region != "global":
        keywords = " OR ".join(region_config["keywords"][:3])  # Use top 3 keywords
        params["q"] = keywords
    
    # Add domain filter for better quality sources
    if region_config["domains"]:
        params["domains"] = ",".join(region_config["domains"][:5])  # Top 5 domains
    
    return params


# Simple in-memory cache with TTL (Phase 1)
_news_cache: Dict[str, tuple[datetime, List[Dict[str, Any]]]] = {}
_cache_ttl_seconds = int(os.getenv("NEWS_CACHE_TTL_SECONDS", "60"))


def _get_cache_key(region: str, category: Optional[str], page_size: int) -> str:
    """Generate cache key for news requests"""
    return f"{region}:{category}:{page_size}"


def _get_from_cache(cache_key: str) -> Optional[List[Dict[str, Any]]]:
    """Get articles from cache if not expired"""
    if cache_key in _news_cache:
        cached_time, cached_data = _news_cache[cache_key]
        if datetime.utcnow() - cached_time < timedelta(seconds=_cache_ttl_seconds):
            logger.debug(f"✅ Cache hit for {cache_key}")
            return cached_data
        else:
            # Expired, remove from cache
            del _news_cache[cache_key]
    return None


def _save_to_cache(cache_key: str, data: List[Dict[str, Any]]):
    """Save articles to cache"""
    _news_cache[cache_key] = (datetime.utcnow(), data)
    logger.debug(f"💾 Cached {len(data)} articles for {cache_key} (TTL: {_cache_ttl_seconds}s)")


@retry_api_call
async def fetch_latest_articles_by_region(
    region: str = "global",
    category: Optional[str] = None,
    include_ai_analysis: bool = True,
    page_size: int = 10
) -> List[Dict[str, Any]]:
    """
    Fetch latest articles for a specific region with enhanced error handling
    Includes retry logic and caching
    """
    if not validate_api_key():
        return [{
            "error": "News API not configured",
            "message": "Please set NEWS_API_KEY in environment variables",
            "region": region
        }]
    
    # Check cache first (only for non-AI requests to avoid stale analysis)
    if not include_ai_analysis:
        cache_key = _get_cache_key(region, category, page_size)
        cached_data = _get_from_cache(cache_key)
        if cached_data:
            return cached_data
    
    try:
        # Use top headlines endpoint for better quality
        url = "https://newsapi.org/v2/top-headlines"
        params = build_news_params(region, category, page_size)
        
        logger.info(f"📰 Fetching news for region: {region}, category: {category}")
        
        # Make request with timeout
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        
        if data.get("status") != "ok":
            error_message = data.get("message", "Unknown error")
            logger.error(f"NewsAPI error: {error_message}")
            
            # Detect rate limiting (429)
            if "rate limit" in error_message.lower() or response.status_code == 429:
                return [{
                    "error": "Upstream rate limited",
                    "message": "NewsAPI rate limit exceeded. Please try again later.",
                    "code": "NEWS_API_RATE_LIMIT",
                    "region": region
                }]
            
            return [{
                "error": "NewsAPI error",
                "message": error_message,
                "region": region
            }]
        
        articles = data.get("articles", [])
        
        if not articles:
            logger.warning(f"No articles found for region: {region}")
            return [{
                "info": "No articles found",
                "message": f"No recent articles available for {region}",
                "region": region
            }]
        
        # Process articles
        processed_articles = []
        for article in articles:
            try:
                processed_article = await process_single_article(article, region, include_ai_analysis)
                processed_articles.append(processed_article)
            except Exception as e:
                logger.error(f"Error processing article: {e}")
                processed_articles.append({
                    "error": f"Processing failed: {str(e)}",
                    "title": article.get("title", "Unknown"),
                    "region": region
                })
        
        # Save to cache if not using AI (to avoid stale analysis)
        if not include_ai_analysis:
            cache_key = _get_cache_key(region, category, page_size)
            _save_to_cache(cache_key, processed_articles)
        
        logger.info(f"✅ Successfully processed {len(processed_articles)} articles for {region}")
        return processed_articles
        
    except requests.exceptions.Timeout:
        logger.error(f"Timeout fetching news for {region}")
        return [{
            "error": "Request timeout",
            "message": "News API request timed out after 30 seconds",
            "region": region
        }]
    except requests.exceptions.RequestException as e:
        logger.error(f"Request error for {region}: {e}")
        # Check if it's a rate limit error
        if hasattr(e, 'response') and e.response and e.response.status_code == 429:
            return [{
                "error": "Upstream rate limited",
                "message": "NewsAPI rate limit exceeded. Please try again later.",
                "code": "NEWS_API_RATE_LIMIT",
                "region": region
            }]
        return [{
            "error": "Network error",
            "message": f"Failed to fetch news: {str(e)}",
            "region": region
        }]
    except Exception as e:
        logger.error(f"Unexpected error fetching news for {region}: {e}")
        return [{
            "error": "Unexpected error",
            "message": f"An unexpected error occurred: {str(e)}",
            "region": region
        }]


async def process_single_article(
    article: Dict[str, Any], 
    region: str, 
    include_ai_analysis: bool = True
) -> Dict[str, Any]:
    """Process a single article with optional AI analysis"""
    
    # Extract basic information
    processed = {
        "title": article.get("title", ""),
        "description": article.get("description", ""),
        "content": article.get("content", ""),
        "url": article.get("url", ""),
        "urlToImage": article.get("urlToImage", ""),
        "publishedAt": article.get("publishedAt", ""),
        "source": {
            "id": article.get("source", {}).get("id"),
            "name": article.get("source", {}).get("name", "Unknown Source")
        },
        "author": article.get("author", ""),
        "region": region,
        "processed_at": datetime.utcnow().isoformat()
    }
    
    # Add AI analysis if requested and content is available
    if include_ai_analysis:
        # Combine title and description for analysis
        analysis_text = f"{processed['title']} {processed['description']}"
        
        if analysis_text.strip():
            try:
                ai_analysis = await analyze_article(analysis_text)
                processed["ai_analysis"] = ai_analysis
                
                # Add simplified verdict based on AI analysis
                certainty = ai_analysis.get("certainty_score", 50)
                if certainty >= 80:
                    processed["verdict"] = "high_confidence"
                elif certainty >= 60:
                    processed["verdict"] = "medium_confidence"
                elif certainty >= 40:
                    processed["verdict"] = "low_confidence"
                else:
                    processed["verdict"] = "uncertain"
                    
            except Exception as e:
                logger.error(f"AI analysis failed for article: {e}")
                processed["ai_analysis"] = {
                    "error": f"AI analysis failed: {str(e)}",
                    "ai_warning": "🚨 Analysis Error"
                }
                processed["verdict"] = "analysis_failed"
        else:
            processed["ai_analysis"] = {
                "error": "Insufficient content for analysis",
                "ai_warning": "⚠️ No Content"
            }
            processed["verdict"] = "insufficient_content"
    
    return processed


async def fetch_all_latest_articles(
    include_ai_analysis: bool = True,
    articles_per_region: int = 5
) -> Dict[str, List[Dict[str, Any]]]:
    """
    Fetch latest articles from all regions
    """
    all_news = {}
    
    for region in REGIONAL_CONFIG.keys():
        try:
            articles = await fetch_latest_articles_by_region(
                region=region,
                include_ai_analysis=include_ai_analysis,
                page_size=articles_per_region
            )
        all_news[region] = articles
            
        except Exception as e:
            logger.error(f"Failed to fetch articles for {region}: {e}")
            all_news[region] = [{
                "error": f"Region fetch failed: {str(e)}",
                "region": region
            }]
    
    return all_news


async def search_news(
    query: str,
    region: Optional[str] = None,
    language: str = "en",
    page_size: int = 20,
    hours_back: int = 168  # 1 week
) -> List[Dict[str, Any]]:
    """
    Search for specific news topics
    """
    if not validate_api_key():
        return [{
            "error": "News API not configured",
            "message": "Please set NEWS_API_KEY in environment variables"
        }]
    
    try:
        url = "https://newsapi.org/v2/everything"
        from_date = (datetime.utcnow() - timedelta(hours=hours_back)).strftime("%Y-%m-%d")
        
        params = {
            "q": query,
            "from": from_date,
            "sortBy": "publishedAt",
            "language": language,
            "pageSize": min(page_size, 100),
            "apiKey": settings.NEWS_API_KEY
        }
        
        # Add regional filtering if specified
        if region and region in REGIONAL_CONFIG:
            region_config = REGIONAL_CONFIG[region]
            if region_config["domains"]:
                params["domains"] = ",".join(region_config["domains"][:3])
        
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        
        if data.get("status") != "ok":
            return [{
                "error": "Search failed",
                "message": data.get("message", "Unknown error")
            }]
        
        articles = data.get("articles", [])
        
        # Process search results
        processed_articles = []
        for article in articles:
            processed = await process_single_article(article, region or "search", False)
            processed_articles.append(processed)
        
        logger.info(f"✅ Search completed: {len(processed_articles)} articles for query '{query}'")
        return processed_articles

    except Exception as e:
        logger.error(f"Search error: {e}")
        return [{
            "error": "Search failed",
            "message": f"An error occurred during search: {str(e)}"
        }]


def get_news_summary(articles: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Generate summary statistics for a list of articles"""
    
    if not articles:
        return {"error": "No articles to summarize"}
    
    # Filter out error entries
    valid_articles = [a for a in articles if not a.get("error")]
    
    if not valid_articles:
        return {"error": "No valid articles found"}
    
    # Calculate statistics
    total_articles = len(valid_articles)
    
    # Verdict distribution
    verdicts = {}
    for article in valid_articles:
        verdict = article.get("verdict", "unknown")
        verdicts[verdict] = verdicts.get(verdict, 0) + 1
    
    # Source distribution
    sources = {}
    for article in valid_articles:
        source = article.get("source", {}).get("name", "Unknown")
        sources[source] = sources.get(source, 0) + 1
    
    # AI analysis statistics
    ai_warnings = {}
    avg_certainty = 0
    certainty_count = 0
    
    for article in valid_articles:
        ai_analysis = article.get("ai_analysis", {})
        if ai_analysis and not ai_analysis.get("error"):
            warning = ai_analysis.get("ai_warning", "Unknown")
            ai_warnings[warning] = ai_warnings.get(warning, 0) + 1
            
            certainty = ai_analysis.get("certainty_score", 0)
            if certainty:
                avg_certainty += certainty
                certainty_count += 1
    
    if certainty_count > 0:
        avg_certainty = round(avg_certainty / certainty_count, 2)
    
    return {
        "total_articles": total_articles,
        "verdict_distribution": verdicts,
        "source_distribution": dict(list(sources.items())[:10]),  # Top 10 sources
        "ai_warning_distribution": ai_warnings,
        "average_certainty_score": avg_certainty,
        "analysis_coverage": f"{certainty_count}/{total_articles}",
        "timestamp": datetime.utcnow().isoformat()
    }