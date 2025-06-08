from fastapi import APIRouter

router = APIRouter()

@router.get("/fetch")
def fetch_news():
    return {"message": "This will fetch latest news headlines."}
