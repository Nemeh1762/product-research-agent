"""FastAPI entry point. Run with: uv run uvicorn app.main:app --reload

Interactive API docs are generated automatically at http://localhost:8000/docs
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # create tables + load the seed catalog on first start
    yield


app = FastAPI(
    lifespan=lifespan,
    title="Product Research Agent API",
    version="0.1.0",
    description="Search, compare and recommend products with traceable sources.",
)

# Allow only our own dashboard to call the API from the browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    """Shows whether each dependency is configured (never shows the keys)."""
    return {
        "status": "ok",
        "llm_configured": bool(settings.llm_provider and settings.llm_api_key),
        "bestbuy_configured": bool(settings.bestbuy_api_key),
    }
