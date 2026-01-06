# app/routers/article_router.py
import logging
from typing import Optional, Dict, Any, List
from fastapi import APIRouter, Query, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse

from app.services.news_service import (
    fetch_latest_articles_by_region, 
    fetch_all_latest_articles,
    search_news,
    get_news_summary
)
from app.services.ai_service import analyze_article
from app.utils import current_timestamp
from app.core.config import settings

# Configure logger
logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/articles/")
async def get_analyzed_articles(
    region: str = Query(default="global", description="Region: usa, europe, mena, asia, global"),
    category: Optional[str] = Query(default=None, description="Category: general, business, health, science, sports, technology"),
    include_ai: bool = Query(default=True, description="Include AI analysis"),
    page_size: int = Query(default=10, ge=1, le=50, description="Number of articles (1-50)")
):
    """
    Fetch and analyze news articles by region with comprehensive filtering
    """
    try:
        logger.info(f"📰 Fetching articles for region: {region}, category: {category}")
        
        articles = await fetch_latest_articles_by_region(
            region=region,
            category=category,
            include_ai_analysis=include_ai,
            page_size=page_size
        )
        
        # Check if we got error responses
        if articles and articles[0].get("error"):
            raise HTTPException(
                status_code=503,
                detail=f"News service error: {articles[0].get('message', 'Unknown error')}"
            )
        
        # Generate summary
        summary = get_news_summary(articles) if articles else {"error": "No articles retrieved"}
        
        return {
            "status": "success",
                "timestamp": current_timestamp(),
                "region": region,
            "category": category,
            "total_articles": len(articles),
            "articles": articles,
            "summary": summary
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_analyzed_articles: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch articles: {str(e)}"
        )


@router.get("/news/live")
async def get_all_news(
    include_ai: bool = Query(default=True, description="Include AI analysis"),
    articles_per_region: int = Query(default=5, ge=1, le=20, description="Articles per region (1-20)")
):
    """
    Fetch and process all news articles across all regions
    """
    try:
        logger.info("🌍 Fetching live news from all regions")
        
        all_articles = await fetch_all_latest_articles(
            include_ai_analysis=include_ai,
            articles_per_region=articles_per_region
        )
        
        # Calculate overall statistics
        total_count = 0
        error_count = 0
        regions_with_data = 0
        
        for region, articles in all_articles.items():
            if articles:
                total_count += len(articles)
                if not articles[0].get("error"):
                    regions_with_data += 1
                else:
                    error_count += 1

        return {
            "status": "success",
            "timestamp": current_timestamp(),
            "total_articles": total_count,
            "regions_processed": len(all_articles),
            "regions_with_data": regions_with_data,
            "regions_with_errors": error_count,
            "data": all_articles
        }
        
    except Exception as e:
        logger.error(f"Error in get_all_news: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch news from all regions: {str(e)}"
        )


@router.get("/articles/live-news")
async def get_live_news_filtered(
    region: Optional[str] = Query(None, description="Filter by region: usa, europe, mena, asia, global"),
    verdict: Optional[str] = Query(None, description="Filter by verdict: high_confidence, medium_confidence, low_confidence, uncertain"),
    language: Optional[str] = Query(None, description="Filter by language code (e.g., en, ar, fr)"),
    min_certainty: Optional[int] = Query(None, ge=0, le=100, description="Minimum certainty score (0-100)"),
    include_ai: bool = Query(default=True, description="Include AI analysis")
):
    """
    Fetch live news articles with advanced filtering options
    """
    try:
        logger.info(f"🔍 Fetching filtered news: region={region}, verdict={verdict}, language={language}")
        
        # Fetch all articles first
        all_articles = await fetch_all_latest_articles(include_ai_analysis=include_ai)
        
        # Apply filters
        filtered_articles = {}
        total_before_filter = 0
        total_after_filter = 0
        
        for reg, articles in all_articles.items():
            # Apply region filter
        if region and reg.lower() != region.lower():
            continue
            
            valid_articles = [a for a in articles if not a.get("error")]
            total_before_filter += len(valid_articles)
            
            filtered_region_articles = []
            
            for article in valid_articles:
                # Apply verdict filter
                if verdict and article.get("verdict") != verdict:
                continue
                
                # Apply language filter
                ai_analysis = article.get("ai_analysis", {})
                if language and ai_analysis.get("language_code", "").lower() != language.lower():
                    continue
                
                # Apply minimum certainty filter
                if min_certainty is not None:
                    certainty = ai_analysis.get("certainty_score", 0)
                    if certainty < min_certainty:
                continue
                
                filtered_region_articles.append(article)
            
            if filtered_region_articles:
                filtered_articles[reg] = filtered_region_articles
                total_after_filter += len(filtered_region_articles)

    return {
        "status": "success",
        "timestamp": current_timestamp(),
        "filters": {
            "region": region,
            "verdict": verdict,
                "language": language,
                "min_certainty": min_certainty
            },
            "total_before_filter": total_before_filter,
            "total_after_filter": total_after_filter,
            "filter_efficiency": f"{total_after_filter}/{total_before_filter}" if total_before_filter > 0 else "0/0",
            "data": filtered_articles
        }
        
    except Exception as e:
        logger.error(f"Error in get_live_news_filtered: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch filtered news: {str(e)}"
        )


@router.get("/articles/search")
async def search_articles(
    query: str = Query(..., description="Search query"),
    region: Optional[str] = Query(None, description="Region filter: usa, europe, mena, asia"),
    language: str = Query(default="en", description="Language code"),
    hours_back: int = Query(default=168, ge=1, le=720, description="Hours to search back (1-720)"),
    page_size: int = Query(default=20, ge=1, le=100, description="Number of results (1-100)")
):
    """
    Search for news articles by keyword with regional filtering
    """
    try:
        logger.info(f"🔍 Searching articles: query='{query}', region={region}")
        
        if len(query.strip()) < 2:
            raise HTTPException(
                status_code=400,
                detail="Search query must be at least 2 characters long"
            )
        
        articles = await search_news(
            query=query,
            region=region,
            language=language,
            page_size=page_size,
            hours_back=hours_back
        )
        
        # Check for errors
        if articles and articles[0].get("error"):
            raise HTTPException(
                status_code=503,
                detail=f"Search service error: {articles[0].get('message', 'Unknown error')}"
            )
        
        # Generate summary
        summary = get_news_summary(articles) if articles else {"error": "No search results"}
        
        return {
            "status": "success",
            "timestamp": current_timestamp(),
            "search_query": query,
            "region": region,
            "language": language,
            "hours_searched": hours_back,
            "total_results": len(articles),
            "articles": articles,
            "summary": summary
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in search_articles: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )


@router.get("/articles/summary")
async def get_articles_summary(
    region: Optional[str] = Query(None, description="Region to summarize"),
    hours_back: int = Query(default=24, ge=1, le=168, description="Hours to include in summary")
):
    """
    Get summary statistics for articles in a specific region or globally
    """
    try:
        if region:
            articles = await fetch_latest_articles_by_region(
                region=region,
                include_ai_analysis=True,
                page_size=50
            )
        else:
            all_articles = await fetch_all_latest_articles(include_ai_analysis=True)
            articles = []
            for region_articles in all_articles.values():
                articles.extend([a for a in region_articles if not a.get("error")])
        
        summary = get_news_summary(articles)
        
        return {
            "status": "success",
            "timestamp": current_timestamp(),
            "region": region or "global",
            "hours_analyzed": hours_back,
            "summary": summary
        }
        
    except Exception as e:
        logger.error(f"Error in get_articles_summary: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate summary: {str(e)}"
        )


@router.post("/articles/analyze-batch")
async def analyze_batch_articles(
    articles_data: List[Dict[str, str]],
    background_tasks: BackgroundTasks
):
    """
    Analyze multiple articles in batch (for custom content)
    Expected format: [{"title": "...", "content": "..."}, ...]
    """
    try:
        if len(articles_data) > 50:
            raise HTTPException(
                status_code=400,
                detail="Maximum 50 articles allowed per batch"
            )
        
        results = []
        
        for i, article_data in enumerate(articles_data):
            try:
                title = article_data.get("title", "")
                content = article_data.get("content", "")
                combined_text = f"{title} {content}".strip()
                
                if not combined_text:
                    results.append({
                        "index": i,
                        "error": "Empty article content",
                        "title": title or "No title"
                    })
                    continue
                
                analysis = await analyze_article(combined_text)
                
                results.append({
                    "index": i,
                    "title": title,
                    "analysis": analysis,
                    "timestamp": current_timestamp()
                })
                
            except Exception as e:
                logger.error(f"Error analyzing article {i}: {e}")
                results.append({
                    "index": i,
                    "error": f"Analysis failed: {str(e)}",
                    "title": article_data.get("title", "Unknown")
                })
        
        # Generate batch summary
        successful_analyses = [r for r in results if not r.get("error")]
        
        return {
            "status": "success",
            "timestamp": current_timestamp(),
            "total_submitted": len(articles_data),
            "successful_analyses": len(successful_analyses),
            "failed_analyses": len(articles_data) - len(successful_analyses),
            "results": results
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in analyze_batch_articles: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Batch analysis failed: {str(e)}"
        )