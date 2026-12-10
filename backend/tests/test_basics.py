import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app
from app.schemas import SearchRequest

client = TestClient(app)


def test_health_does_not_leak_keys():
    body = client.get("/api/health").json()
    assert body["status"] == "ok"
    assert "llm_api_key" not in body
    assert "bestbuy_api_key" not in body


def test_valid_search_request():
    req = SearchRequest(category="laptop", budget_max=1200, currency="USD", language="ar")
    assert req.budget_max == 1200


def test_budget_min_above_max_is_rejected():
    with pytest.raises(ValidationError):
        SearchRequest(category="laptop", budget_min=2000, budget_max=1000)


def test_unknown_currency_is_rejected():
    with pytest.raises(ValidationError):
        SearchRequest(category="laptop", currency="BTC")
