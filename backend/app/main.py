"""FastAPI entry point. Run with: uv run uvicorn app.main:app --reload

Interactive API docs are generated automatically at http://localhost:8000/docs
"""

import logging
import secrets
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session

from app.agent import run_agent
from app.config import settings
from app.db import get_session, init_db
from app.history import get_saved, list_searches, to_csv
from app.llm import LLM, LLMError, get_llm
from app.schemas import SearchQuery, SearchResponse, SearchSummary

# Uvicorn's own logger, so these lines show in the same terminal. We log ids, status and
# timing only: never the user's text, and never a key.
logger = logging.getLogger("uvicorn.error")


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
        "access_key_required": bool(settings.access_key),
    }


def check_access(x_access_key: str = Header(default="")) -> None:
    """FastAPI dependency: refuse the request if an access key is set and does not match."""
    # compare_digest takes the same time for every wrong key, so timing gives nothing away.
    if settings.access_key and not secrets.compare_digest(
        x_access_key.encode(), settings.access_key.encode()
    ):
        raise HTTPException(status_code=401, detail="Wrong or missing access key")


def llm_or_503() -> LLM:
    """FastAPI dependency: the LLM, or a clear 503 error if it is not set up."""
    try:
        return get_llm()
    except LLMError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error


# A plain `def`: FastAPI runs it in a worker thread, so a slow search does not block others.
@app.post("/api/search", response_model=SearchResponse, dependencies=[Depends(check_access)])
def search(
    body: SearchQuery,
    session: Session = Depends(get_session),
    llm: LLM = Depends(llm_or_503),
) -> SearchResponse:
    """Run the agent on a shopping request in Arabic or English.

    Returns the ranked products, warnings and the step-by-step trace. Usually takes a
    few seconds. `status` is done, failed or needs_clarification.
    """
    result = run_agent(body.query, llm, session)
    logger.info("search %s: %s in %s ms", result.search_id, result.status, result.latency_ms)
    return result


@app.get("/api/searches", response_model=list[SearchSummary], dependencies=[Depends(check_access)])
def searches(
    q: str = Query(default="", max_length=500, description="Only searches containing this text"),
    limit: int = Query(default=50, ge=1, le=200),
    session: Session = Depends(get_session),
) -> list[SearchSummary]:
    """The search history, newest first."""
    return list_searches(session, q, limit)


def saved_or_404(search_id: int, session: Session = Depends(get_session)) -> SearchResponse:
    """FastAPI dependency: one saved search, or a 404 error."""
    saved = get_saved(session, search_id)
    if saved is None:
        raise HTTPException(status_code=404, detail="There is no saved search with this id")
    return saved


@app.get("/api/searches/{search_id}", response_model=SearchResponse, dependencies=[Depends(check_access)])
def one_search(saved: SearchResponse = Depends(saved_or_404)) -> SearchResponse:
    """One past search, exactly as it was first shown."""
    return saved


@app.get("/api/searches/{search_id}/export", dependencies=[Depends(check_access)])
def export(
    format: Literal["json", "csv"] = "json",
    saved: SearchResponse = Depends(saved_or_404),
) -> Response:
    """Download one search. JSON has everything; CSV has the comparison table."""
    if format == "csv":
        content, media_type = to_csv(saved), "text/csv; charset=utf-8"
    else:
        content, media_type = saved.model_dump_json(indent=2), "application/json"
    filename = f"search-{saved.search_id}.{format}"
    return Response(content, media_type=media_type,
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})
