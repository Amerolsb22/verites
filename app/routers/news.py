import logging
from typing import Optional, Dict, Any
from fastapi import APIRouter, Query, HTTPException
from app.services.news_service import fetch_latest_articles_by_region, search_news
from app.utils import clean_text, detect_language, current_timestamp

# Configure logger
logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/fetch")
async def fetch_news(
    region: str = Query(default="global", description="Region: usa, europe, mena, asia, global"),
    category: Optional[str] = Query(default=None, description="News category"),
    count: int = Query(default=10, ge=1, le=50, description="Number of articles to fetch")
):
    """
    Fetch latest news headlines for a specific region
    """
    try:
        logger.info(f"📰 Fetching {count} news articles for region: {region}")
        
        articles = await fetch_latest_articles_by_region(
            region=region,
            category=category,
            include_ai_analysis=False,  # Just headlines, no AI analysis
            page_size=count
        )
        
        # Check for service errors
        if articles and articles[0].get("error"):
            raise HTTPException(
                status_code=503,
                detail=f"News service unavailable: {articles[0].get('message', 'Unknown error')}"
            )
        
        return {
            "status": "success",
            "message": f"Successfully fetched {len(articles)} news headlines for {region}",
            "region": region,
            "category": category,
            "count": len(articles),
            "timestamp": current_timestamp(),
            "articles": articles
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in fetch_news: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch news: {str(e)}"
        )


@router.get("/search")
async def search_news_endpoint(
    query: str = Query(..., min_length=2, description="Search query"),
    region: Optional[str] = Query(default=None, description="Region filter"),
    language: str = Query(default="en", description="Language code"),
    hours: int = Query(default=24, ge=1, le=168, description="Hours to search back"),
    limit: int = Query(default=20, ge=1, le=100, description="Maximum results")
):
    """
    Search for news articles by keyword
    """
    try:
        logger.info(f"🔍 Searching news: '{query}' in region: {region or 'all'}")
        
        results = await search_news(
            query=query,
            region=region,
            language=language,
            page_size=limit,
            hours_back=hours
        )
        
        # Check for service errors
        if results and results[0].get("error"):
            raise HTTPException(
                status_code=503,
                detail=f"Search service unavailable: {results[0].get('message', 'Unknown error')}"
            )
        
        return {
            "status": "success",
            "message": f"Found {len(results)} articles matching '{query}'",
            "search_query": query,
            "region": region,
            "language": language,
            "hours_searched": hours,
            "results_count": len(results),
            "timestamp": current_timestamp(),
            "articles": results
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in search_news_endpoint: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )


@router.get("/regions")
async def get_supported_regions():
    """
    Get list of supported regions and their configurations
    """
    try:
        from app.services.news_service import REGIONAL_CONFIG
        
        regions_info = {}
        for region, config in REGIONAL_CONFIG.items():
            regions_info[region] = {
                "name": region.upper(),
                "description": f"News from {region.replace('_', ' ').title()}",
                "keywords": config["keywords"][:3],  # Show first 3 keywords
                "language": config["language"],
                "top_sources": config["domains"][:3] if config["domains"] else []
            }
        
        return {
            "status": "success",
            "timestamp": current_timestamp(),
            "supported_regions": list(REGIONAL_CONFIG.keys()),
            "total_regions": len(REGIONAL_CONFIG),
            "regions_info": regions_info
        }
        
    except Exception as e:
        logger.error(f"Error in get_supported_regions: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get regions info: {str(e)}"
        )


@router.get("/categories")
async def get_supported_categories():
    """
    Get list of supported news categories
    """
    try:
        from app.services.news_service import NEWS_CATEGORIES
        
        categories_info = {}
        for category in NEWS_CATEGORIES:
            categories_info[category] = {
                "name": category.title(),
                "description": f"{category.title()} news and updates"
            }
        
        return {
            "status": "success",
            "timestamp": current_timestamp(),
            "supported_categories": NEWS_CATEGORIES,
            "total_categories": len(NEWS_CATEGORIES),
            "categories_info": categories_info
        }
        
    except Exception as e:
        logger.error(f"Error in get_supported_categories: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get categories info: {str(e)}"
        )


def process_article(article: Dict[str, Any]) -> Dict[str, Any]:
    """
    Process a single article with basic cleaning and language detection
    This function is kept for backward compatibility but enhanced with error handling
    """
    try:
        title = clean_text(article.get("title", ""))
        content = clean_text(article.get("content", ""))
        description = clean_text(article.get("description", ""))
        
        # Combine text for language detection
        combined_text = f"{title} {description} {content}".strip()
        lang = detect_language(combined_text) if combined_text else "unknown"
        
        # Generate a basic summary
        summary = ""
        if content:
            summary = (content[:200] + "...") if len(content) > 200 else content
        elif description:
            summary = (description[:200] + "...") if len(description) > 200 else description
        
        # Basic credibility assessment (simplified)
        verdict = "unknown"
        if article.get("url") and "http" in str(article.get("url", "")):
            suspicious_words = ["urgent", "breaking", "alert", "shocking", "exclusive"]
            if any(word in title.lower() for word in suspicious_words):
                if len(combined_text) < 100:  # Very short content
                    verdict = "suspicious"
                else:
                    verdict = "needs_verification"
            elif len(combined_text) > 100:  # Reasonable content length
                verdict = "likely_accurate"
        
        return {
            "title": title,
            "cleaned_title": title,
            "description": description,
            "content": content,
            "summary": summary,
            "url": article.get("url", ""),
            "urlToImage": article.get("urlToImage", ""),
            "source": {
                "id": article.get("source", {}).get("id"),
                "name": article.get("source", {}).get("name", "Unknown Source")
            },
            "author": article.get("author", ""),
            "published_at": article.get("publishedAt", ""),
            "region": article.get("region", "unknown"),
            "language": lang,
            "analysis_time": current_timestamp(),
            "verdict": verdict,
            "processing_status": "success"
        }
        
    except Exception as e:
        logger.error(f"Error processing article: {e}")
        return {
            "error": f"Processing failed: {str(e)}",
            "title": article.get("title", "Unknown"),
            "url": article.get("url", ""),
            "processing_status": "failed"
        }