"""Tests for the history, the export and the access key, through the real API."""

import csv
import io

import pytest

from app.config import settings
from app.history import safe_cell
from app.main import app, llm_or_503
from tests.test_agent import NOT_SHOPPING, FakeLLM
from tests.test_api import client  # noqa: F401  (a pytest fixture)


def search(client, query="gaming laptop"):
    return client.post("/api/search", json={"query": query}).json()


def test_history_lists_the_newest_first(client):
    first, second = search(client, "gaming laptop"), search(client, "لابتوب للدراسة")
    history = client.get("/api/searches").json()

    assert [h["search_id"] for h in history] == [second["search_id"], first["search_id"]]
    assert history[0]["query"] == "لابتوب للدراسة"
    assert history[0]["headline"] == second["recommendation"]["headline"]
    assert history[0]["result_count"] == len(second["comparison"]["products"])


def test_history_can_be_filtered_and_limited(client):
    search(client, "gaming laptop"), search(client, "لابتوب للدراسة")
    assert len(client.get("/api/searches", params={"q": "gaming"}).json()) == 1
    assert client.get("/api/searches", params={"q": "%"}).json() == []  # plain text, not a wildcard
    assert len(client.get("/api/searches", params={"limit": 1}).json()) == 1
    assert client.get("/api/searches", params={"limit": 0}).status_code == 422


def test_an_old_search_opens_exactly_as_it_was(client):
    result = search(client)
    assert client.get(f"/api/searches/{result['search_id']}").json() == result


def test_a_search_without_results_is_in_the_history_too(client):
    app.dependency_overrides[llm_or_503] = lambda: FakeLLM(NOT_SHOPPING)
    result = search(client, "how are you?")
    assert client.get("/api/searches").json()[0]["status"] == "needs_clarification"
    csv_text = client.get(f"/api/searches/{result['search_id']}/export?format=csv").text
    assert len(csv_text.strip().splitlines()) == 1  # only the header


def test_unknown_search_is_404(client):
    assert client.get("/api/searches/999").status_code == 404
    assert client.get("/api/searches/999/export").status_code == 404


def test_json_export_has_everything(client):
    result = search(client)
    response = client.get(f"/api/searches/{result['search_id']}/export")
    assert response.json() == result
    assert "attachment" in response.headers["content-disposition"]


def test_csv_export_has_one_row_per_product(client):
    result = search(client)
    response = client.get(f"/api/searches/{result['search_id']}/export?format=csv")
    rows = list(csv.DictReader(io.StringIO(response.content.decode("utf-8-sig"))))

    products = result["comparison"]["products"]
    assert [r["name"] for r in rows] == [p["name"] for p in products]
    assert rows[0]["url"] == products[0]["url"] and rows[0]["converted_currency"] == "USD"


def test_unknown_export_format_is_refused(client):
    result = search(client)
    assert client.get(f"/api/searches/{result['search_id']}/export?format=exe").status_code == 422


def test_a_product_name_cannot_be_an_excel_formula():
    assert safe_cell('=HYPERLINK("http://evil.example")').startswith("'")
    assert safe_cell("Zentek AirBook 14") == "Zentek AirBook 14"
    assert safe_cell(-5) == -5  # real numbers are left alone


@pytest.mark.parametrize("path", ["/api/searches", "/api/searches/1", "/api/searches/1/export"])
def test_access_key_protects_the_api_when_it_is_set(client, monkeypatch, path):
    search(client)
    monkeypatch.setattr(settings, "access_key", "let-me-in")
    assert client.get(path).status_code == 401
    assert client.get(path, headers={"X-Access-Key": "wrong"}).status_code == 401
    assert client.get(path, headers={"X-Access-Key": "let-me-in"}).status_code == 200
    assert client.post("/api/search", json={"query": "laptop"}).status_code == 401
    assert client.get("/api/health").json()["access_key_required"] is True
