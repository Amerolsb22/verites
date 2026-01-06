from fastapi import APIRouter
from app.models.news import NewsRequest, NewsResponse
from app.core import nlp_models, prediction_service
import random

router = APIRouter()

@router.post("/analyze-news", response_model=NewsResponse)
async def analyze_news(news: NewsRequest):
    authenticity = nlp_models.analyze_authenticity(news.content)
    sentiment = nlp_models.analyze_sentiment(news.content)
    entities = nlp_models.extract_entities(news.content)
    impact = prediction_service.predict_impact(entities)
    life_impact_index = random.randint(50, 95)
    author_profile = prediction_service.profile_author(news.author)
    confidence_score = random.randint(70, 95)

    return NewsResponse(
        authenticity=authenticity,
        sentiment=sentiment,
        entities=entities,
        impact=impact,
        life_impact_index=life_impact_index,
        author_profile=author_profile,
        confidence_score=confidence_score
    )