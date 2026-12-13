"""FastAPI entry point. Run with: uv run uvicorn app.main:app --reload

Interactive API docs are generated automatically at http://localhost:8000/docs
"""

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session

from app.agent import run_agent
from app.config import settings
from app.db import get_session, init_db
from app.llm import LLM, LLMError, get_llm
from app.schemas import SearchQuery, SearchResponse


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
        "live_source": "dummyjson",  # needs no key
    }


def llm_or_503() -> LLM:
    """FastAPI dependency: the LLM, or a clear 503 error if it is not set up."""
    try:
        return get_llm()
    except LLMError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error


# A plain `def`: FastAPI runs it in a worker thread, so a slow search does not block others.
@app.post("/api/search", response_model=SearchResponse)
def search(
    body: SearchQuery,
    session: Session = Depends(get_session),
    llm: LLM = Depends(llm_or_503),
) -> SearchResponse:
    """Run the agent on a shopping request in Arabic or English.

    Returns the ranked products, warnings and the step-by-step trace. Usually takes a
    few seconds. `status` is done, failed or needs_clarification.
    """
    return run_agent(body.query, llm, session)
