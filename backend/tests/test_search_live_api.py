"""Tests for the live product tool. A fake network is used, shaped like real DummyJSON replies."""

import httpx
import pytest
from tenacity import wait_none

from app.schemas import SearchRequest
from app.tools.compare_products import compare_products
from app.tools.search_live_api import SearchLiveArgs, SourceUnavailable, search_live_api


def raw(id=78, **changes) -> dict:
    """One product as DummyJSON sends it."""
    values = {
        "id": id, "title": "Lenovo Yoga 920", "brand": "Lenovo", "category": "laptops",
        "price": 1099.99, "availabilityStatus": "In Stock", "tags": ["laptops"],
        "meta": {"updatedAt": "2025-09-24T18:18:32.504Z"},
    }
    return values | changes


def reply(*products) -> httpx.Response:
    return httpx.Response(200, json={"products": list(products), "total": len(products)})


def search(*answers, category="laptop", **args):
    """Run the tool against these answers, in order. Returns (products, requests)."""
    requests, queue = [], list(answers)

    def handler(request):
        requests.append(request)
        answer = queue.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    found = search_live_api(
        SearchLiveArgs(category=category, **args), httpx.MockTransport(handler), wait=wait_none()
    )
    return found, requests


def test_returns_the_shared_format():
    found, requests = search(reply(raw()))
    p = found[0]
    assert (p.source, p.source_id, p.name, p.brand) == ("dummyjson", "78", "Lenovo Yoga 920", "Lenovo")
    assert (p.category, p.price, p.availability) == ("laptop", 1099.99, "in_stock")
    assert p.url == "https://dummyjson.com/products/78"
    assert p.price_updated_at.year == 2025 and p.retrieved_at.tzinfo
    assert requests[0].url.path == "/products/search"
    assert requests[0].url.params["q"] == "laptop"


def test_what_the_source_does_not_say_is_flagged_not_invented():
    p = search(reply(raw()), specs={"ram_gb_min": 16})[0][0]
    assert p.currency == "USD" and "currency" in p.missing_fields  # assumed, and we say so
    assert p.specs == {} and "specs.ram_gb" in p.missing_fields
    assert p.model_number is None


def test_missing_fields_are_flagged():
    p = search(reply({"id": 1, "title": "X", "category": "laptops"}))[0][0]
    assert p.price is None and p.availability is None and p.price_updated_at is None
    assert {"price", "availability"} <= set(p.missing_fields)


@pytest.mark.parametrize(
    "status, expected",
    [("In Stock", "in_stock"), ("Low Stock", "in_stock"), ("Out of Stock", "out_of_stock"),
     ("Coming Soon", None)],
)
def test_availability(status, expected):
    assert search(reply(raw(availabilityStatus=status)))[0][0].availability == expected


# --- Search results that only mention the word ---


def test_wrong_categories_are_dropped():
    pot = raw(1, title="Silver Pot", category="kitchen-accessories", tags=["cookware"])
    assert search(reply(pot), category="monitor")[0] == []


def test_phone_means_smartphones_not_phone_accessories():
    phone = raw(1, title="iPhone X", category="smartphones", tags=["smartphones"])
    case = raw(2, title="iPhone Case", category="mobile-accessories", tags=["phone accessories"])
    found, requests = search(reply(phone, case), category=" Phone ")
    assert [p.name for p in found] == ["iPhone X"]
    assert found[0].category == "phone"  # our own name, same as the catalog's
    assert requests[0].url.params["q"] == "smartphone"


def test_tags_count_as_category():
    pods = raw(category="mobile-accessories", tags=["over-ear headphones"])
    assert len(search(reply(pods), category="headphones")[0]) == 1


def test_keywords_sort_but_never_remove():
    found, _ = search(reply(raw(1, title="Asus"), raw(2, title="Dell")), keywords=["dell"])
    assert [p.name for p in found] == ["Dell", "Asus"]


# --- Failures ---


def test_no_results_is_an_empty_list():
    assert search(reply())[0] == []


@pytest.mark.parametrize("failure", [httpx.Response(503), httpx.ReadTimeout("slow")])
def test_temporary_failure_is_retried(failure):
    found, requests = search(failure, reply(raw()))
    assert len(found) == 1 and len(requests) == 2


@pytest.mark.parametrize(
    "answers",
    [
        [httpx.Response(503)] * 3,
        [httpx.ReadTimeout("slow")] * 3,
        [httpx.ConnectError("no internet")],
        [httpx.Response(429)],
        [httpx.Response(200, text="<html>not json</html>")],
        [httpx.Response(200, json={"surprise": True})],
        [httpx.Response(200, json={"products": [{"id": 1, "price": "free"}]})],
    ],
    ids=["503", "timeout", "offline", "rate-limit", "not-json", "wrong-shape", "bad-product"],
)
def test_source_failure_is_an_error_never_an_empty_list(answers):
    with pytest.raises(SourceUnavailable):
        search(*answers)  # an extra request would fail the test: the queue is empty


# --- Together with the next tool ---


def test_results_can_be_compared():
    found, _ = search(reply(raw(1), raw(2, price=1999.99)))
    request = SearchRequest(category="laptop", budget_max=4500, currency="SAR")
    result = compare_products(found, request)
    assert result.products[0].price_converted == 4124.96  # 1099.99 x 3.75
    assert result.products[0].is_stale  # last updated in 2025
    assert result.excluded[0].reason == "over budget"
