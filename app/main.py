from fastapi import FastAPI
from app.routers import news

app = FastAPI(
    title="Veritas-Live API",
    description="AI-powered news prediction and analysis API",
    version="0.1.0",
)

# Include Routers
app.include_router(news.router, prefix="/news", tags=["News"])

@app.get("/")
def read_root():
    return {"message": "Welcome to Veritas-Live API"}
