from pydantic import BaseModel
from typing import List, Dict

class NewsRequest(BaseModel):
    title: str
    content: str
    author: str
    source: str

class NewsResponse(BaseModel):
    authenticity: str
    sentiment: str
    entities: List[str]
    impact: Dict[str, str]
    life_impact_index: int
    author_profile: Dict[str, str]
    confidence_score: int