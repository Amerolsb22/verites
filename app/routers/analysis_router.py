import logging
from typing import Dict, Any, List
from fastapi import APIRouter, HTTPException, BackgroundTasks, Request
from pydantic import BaseModel, Field, validator
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.services.ai_service import analyze_article, get_analysis_summary
from app.utils import current_timestamp
from app.core.rate_limit import get_ai_rate_limit
from app.core.budget import get_budget_tracker

# Configure logger
logger = logging.getLogger(__name__)

router = APIRouter()

# Import limiter from main app state (will be set during app startup)
limiter = Limiter(key_func=get_remote_address)


class ArticleRequest(BaseModel):
    content: str = Field(
        ..., 
        min_length=10,
        max_length=50000,
        example="The Federal Reserve announced an interest rate cut today. Market analysts predict this will boost gold and cryptocurrency prices while potentially impacting stock markets negatively."
    )
    
    @validator('content')
    def validate_content(cls, v):
        if not v.strip():
            raise ValueError('Article content cannot be empty or only whitespace')
        return v.strip()


class BatchAnalysisRequest(BaseModel):
    articles: List[str] = Field(
        ...,
        min_items=1,
        max_items=25,
        description="List of article contents to analyze (max 25 per batch)"
    )
    
    @validator('articles')
    def validate_articles(cls, v):
        if not v:
            raise ValueError('Articles list cannot be empty')
        
        cleaned_articles = []
        for i, article in enumerate(v):
            if not isinstance(article, str):
                raise ValueError(f'Article {i} must be a string')
            
            cleaned = article.strip()
            if len(cleaned) < 10:
                raise ValueError(f'Article {i} must be at least 10 characters long')
            if len(cleaned) > 50000:
                raise ValueError(f'Article {i} exceeds maximum length of 50,000 characters')
            
            cleaned_articles.append(cleaned)
        
        return cleaned_articles


class AnalysisResponse(BaseModel):
    status: str
    timestamp: str
    analysis: Dict[str, Any]


class BatchAnalysisResponse(BaseModel):
    status: str
    timestamp: str
    total_articles: int
    successful_analyses: int
    failed_analyses: int
    summary: Dict[str, Any]
    results: List[Dict[str, Any]]


@router.post("/analyze", response_model=AnalysisResponse, tags=["AI Analysis"])
@limiter.limit(get_ai_rate_limit())
async def analyze_article_endpoint(request_obj: Request, request: ArticleRequest) -> Dict[str, Any]:
    """
    Analyze a single news article for credibility, market impact, and geopolitical significance.
    
    **Features:**
    - Multi-language support (auto-detected)
    - Market impact prediction (stocks, crypto, gold, oil, etc.)
    - Credibility assessment with certainty scoring
    - Manipulation/bias detection
    - Geopolitical impact analysis
    
    **Rate Limit:** 20 requests/minute (configurable via RATE_LIMIT_AI)
    
    **Returns:**
    - Language detection results
    - AI-powered analysis in detected language
    - Market impact predictions with confidence scores
    - Credibility warnings and certainty metrics
    """
    try:
        logger.info(f"🔍 Analyzing article content ({len(request.content)} characters)")
        
        result = await analyze_article(request.content)
        
        if result.get("error"):
            # If there's an error, return it but don't fail the request
            logger.warning(f"Analysis completed with error: {result['error']}")
        else:
            logger.info("✅ Article analysis completed successfully")
        
        return {
            "status": "success",
            "timestamp": current_timestamp(),
            "analysis": result
        }
        
    except ValueError as e:
        logger.error(f"Validation error in analyze_article_endpoint: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error in analyze_article_endpoint: {e}")
        raise HTTPException(
            status_code=500, 
            detail=f"Analysis service temporarily unavailable: {str(e)}"
        )


@router.post("/analyze-batch", response_model=BatchAnalysisResponse, tags=["AI Analysis"])
@limiter.limit(get_ai_rate_limit())
async def analyze_batch_endpoint(
    request_obj: Request,
    request: BatchAnalysisRequest,
    background_tasks: BackgroundTasks
) -> Dict[str, Any]:
    """
    Analyze multiple articles in a single batch request for efficiency.
    
    **Features:**
    - Process up to 25 articles simultaneously
    - Aggregate statistics and insights
    - Individual analysis results for each article
    - Performance optimized for bulk processing
    
    **Rate Limit:** 20 requests/minute (configurable via RATE_LIMIT_AI)
    **Token Budget:** Enforced cumulatively across batch
    
    **Use Cases:**
    - Bulk news analysis
    - Historical article processing
    - Research and analytics workflows
    - Content moderation at scale
    """
    try:
        logger.info(f"📊 Starting batch analysis of {len(request.articles)} articles")
        
        results = []
        successful_count = 0
        failed_count = 0
        
        for i, article_content in enumerate(request.articles):
            try:
                logger.debug(f"Analyzing article {i+1}/{len(request.articles)}")
                
                analysis = await analyze_article(article_content)
                
                result_entry = {
                    "index": i,
                    "status": "success" if not analysis.get("error") else "partial",
                    "analysis": analysis,
                    "article_length": len(article_content),
                    "timestamp": current_timestamp()
                }
                
                if analysis.get("error"):
                    result_entry["warning"] = "Analysis completed with errors"
                    failed_count += 1
                else:
                    successful_count += 1
                
                results.append(result_entry)
                
            except Exception as e:
                logger.error(f"Error analyzing article {i}: {e}")
                failed_count += 1
                results.append({
                    "index": i,
                    "status": "failed",
                    "error": str(e),
                    "article_length": len(article_content),
                    "timestamp": current_timestamp()
                })
        
        # Generate summary statistics
        valid_analyses = [r["analysis"] for r in results if r.get("analysis") and not r["analysis"].get("error")]
        summary = get_analysis_summary(valid_analyses) if valid_analyses else {"error": "No valid analyses to summarize"}
        
        logger.info(f"✅ Batch analysis completed: {successful_count} successful, {failed_count} failed")
        
        return {
            "status": "completed",
            "timestamp": current_timestamp(),
            "total_articles": len(request.articles),
            "successful_analyses": successful_count,
            "failed_analyses": failed_count,
            "summary": summary,
            "results": results
        }
        
    except ValueError as e:
        logger.error(f"Validation error in analyze_batch_endpoint: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error in analyze_batch_endpoint: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Batch analysis service temporarily unavailable: {str(e)}"
        )


@router.get("/health", tags=["System"])
async def analysis_health_check():
    """
    Check the health and availability of the AI analysis service.
    
    **Returns:**
    - Service status and configuration
    - OpenAI API connectivity status
    - Feature availability flags
    """
    try:
        from app.core.config import settings
        from app.services.ai_service import client
        
        # Test basic analysis capability
        test_result = await analyze_article("This is a test article for health checking.")
        
        # Get budget status
        budget_status = get_budget_tracker().get_status()
        
        health_status = {
            "service": "AI Analysis API",
            "status": "healthy",
            "timestamp": current_timestamp(),
            "configuration": {
                "model": settings.MODEL_NAME,
                "max_tokens": settings.MAX_TOKENS,
                "temperature": settings.TEMPERATURE,
                "openai_configured": bool(client and settings.OPENAI_API_KEY),
                "multilingual_enabled": settings.ENABLE_MULTILINGUAL_ANALYSIS,
                "credibility_tracking": settings.ENABLE_CREDIBILITY_TRACKER,
                "event_logging": settings.ENABLE_EVENT_IMPACT_LOGGING
            },
            "budget": budget_status,
            "capabilities": {
                "language_detection": True,
                "market_impact_analysis": True,
                "credibility_assessment": True,
                "manipulation_detection": True,
                "batch_processing": True
            },
            "test_analysis": {
                "completed": not test_result.get("error"),
                "error": test_result.get("error") if test_result.get("error") else None
            }
        }
        
        if test_result.get("error"):
            health_status["status"] = "degraded"
            health_status["warning"] = "Test analysis failed - service may be impaired"
        
        return health_status
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "service": "AI Analysis API",
            "status": "unhealthy",
            "timestamp": current_timestamp(),
            "error": str(e),
            "message": "Analysis service is currently unavailable"
        }


@router.get("/stats", tags=["Analytics"])
async def get_analysis_statistics():
    """
    Get aggregated statistics about analysis performance and usage.
    
    **Note:** This endpoint reads from log files to provide insights.
    In production, consider implementing a proper analytics database.
    """
    try:
        from app.core.config import settings
        import json
        import os
        
        stats = {
            "timestamp": current_timestamp(),
            "log_file_status": {},
            "recent_activity": {},
            "error": None
        }
        
        # Check log files
        log_files = {
            "memory_log": settings.MEMORY_LOG_PATH,
            "event_log": settings.EVENT_LOG_PATH
        }
        
        for log_name, log_path in log_files.items():
            try:
                if os.path.exists(log_path):
                    file_size = os.path.getsize(log_path)
                    with open(log_path, 'r', encoding='utf-8') as f:
                        line_count = sum(1 for _ in f)
                    
                    stats["log_file_status"][log_name] = {
                        "exists": True,
                        "size_bytes": file_size,
                        "line_count": line_count,
                        "size_mb": round(file_size / (1024 * 1024), 2)
                    }
                else:
                    stats["log_file_status"][log_name] = {
                        "exists": False,
                        "message": "Log file not yet created"
                    }
            except Exception as e:
                stats["log_file_status"][log_name] = {
                    "error": str(e)
                }
        
        return stats
        
    except Exception as e:
        logger.error(f"Error generating statistics: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate statistics: {str(e)}"
        )