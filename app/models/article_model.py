from pydantic import BaseModel

class Article(BaseModel):
    title: str
    content: str
    author: str = None
    source: str = None
    published_at: str = None
    url: str = None
