from fastapi import FastAPI
from app.api.v1.endpoints import analyze

app = FastAPI()

app.include_router(analyze.router, prefix="/v1")