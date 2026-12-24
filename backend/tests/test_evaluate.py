"""The labelled queries must keep passing offline, so a ranking change that breaks them is seen."""

import json

import pytest
from sqlmodel import Session, SQLModel, create_engine

from app.agent import run_agent
from app.db import load_seed_catalog
from app.schemas import SearchRequest
from scripts.evaluate import QUERIES, OfflineLLM, measure, offline_source, wrong_fields

CASES = json.loads(QUERIES.read_text(encoding="utf-8"))


def test_there_are_enough_queries_in_both_languages():
    assert len(CASES) >= 10
    assert {case["lang"] for case in CASES} == {"ar", "en"}


@pytest.mark.parametrize("case", CASES, ids=lambda case: str(case["id"]))
def test_labelled_query_offline(case):
    engine = create_engine("sqlite://")
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        load_seed_catalog(session)
        row = measure(case, run_agent(case["query"], OfflineLLM(case), session, live_search=offline_source))
    assert row["status_ok"] and row["recommendation_ok"]
    assert (row["precision"], row["recall"]) == (1, 1)


def test_wrong_fields_are_counted():
    actual = SearchRequest(category="laptop", budget_max=900, currency="USD")
    assert wrong_fields({"category": "laptop", "budget_max": 1000, "currency": "USD"}, actual) == ["budget_max"]
