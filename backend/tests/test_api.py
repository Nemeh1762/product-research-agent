"""Tests for POST /api/search. The LLM, the database and the live source are replaced."""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.db import get_session, load_seed_catalog
from app.llm import LLMError
from app.main import app, llm_or_503
from tests.test_agent import GOOD_PLAN, LAPTOP, FakeLLM, live_ok


@pytest.fixture
def client(monkeypatch):
    # StaticPool: one in-memory database shared by the test and the server thread.
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        load_seed_catalog(session)

    def test_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = test_session
    app.dependency_overrides[llm_or_503] = lambda: FakeLLM(LAPTOP, *GOOD_PLAN)
    monkeypatch.setattr("app.tools.search_live_api.search_live_api", live_ok)
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_search_returns_ranked_products_and_trace(client):
    response = client.post("/api/search", json={"query": "بدي لابتوب للألعاب تحت 1200 دولار"})
    body = response.json()

    assert response.status_code == 200
    assert body["status"] == "done"
    assert body["request"]["category"] == "laptop"
    assert body["comparison"]["products"][0]["rank"] == 1
    assert [s["tool"] for s in body["trace"]] == ["search_live_api", "search_catalog", "compare_products", "finish", "recommend"]


@pytest.mark.parametrize("query", ["", "x", "a" * 501])
def test_query_length_is_checked(client, query):
    assert client.post("/api/search", json={"query": query}).status_code == 422


def test_missing_llm_key_is_a_clear_503(client, monkeypatch):
    def no_key():
        raise LLMError("LLM_API_KEY and LLM_MODEL must be set in .env")

    app.dependency_overrides.pop(llm_or_503)  # use the real dependency...
    monkeypatch.setattr("app.main.get_llm", no_key)  # ...with no key set

    response = client.post("/api/search", json={"query": "gaming laptop"})
    assert response.status_code == 503
    assert "LLM_API_KEY" in response.json()["detail"]
