from datetime import datetime, timedelta, timezone

import pytest

from app.config import RANK_WEIGHTS
from app.currency import convert
from app.schemas import FoundProduct, SearchRequest
from app.tools.compare_products import compare_products

NOW = datetime(2026, 12, 10, tzinfo=timezone.utc)


def product(id, price=1000, currency="USD", age_days=0, **changes) -> FoundProduct:
    """A good product. Each test changes only what it is about."""
    values = {
        "source": "seed", "source_id": id, "name": f"Laptop {id}", "category": "laptop",
        "price": price, "currency": currency, "availability": "in_stock",
        "url": "https://example.com", "retrieved_at": NOW, "model_number": id,
        "price_updated_at": None if age_days is None else NOW - timedelta(days=age_days),
    }
    return FoundProduct(**(values | changes))


def compare(*products, **request):
    request.setdefault("currency", "USD")
    return compare_products(list(products), SearchRequest(category="laptop", **request), now=NOW)


def ids(comparison):
    return [p.source_id for p in comparison.products]


# --- Currency ---


@pytest.mark.parametrize(
    "amount, source, target, expected",
    [
        (100, "USD", "USD", 100),
        (100, "USD", "SAR", 375),
        (709, "JOD", "USD", 1000),
        (70.9, "JOD", "SAR", 375),
        (None, "USD", "SAR", None),
        (100, "XYZ", "USD", None),
        (100, None, "USD", None),
    ],
)
def test_convert(amount, source, target, expected):
    assert convert(amount, source, target) == expected


def test_original_price_is_kept_beside_the_converted_one():
    result = compare(product("a", price=709, currency="JOD"))
    p = result.products[0]
    assert (p.price, p.currency, p.price_converted) == (709, "JOD", 1000)
    assert result.currency == "USD" and result.rates_date


def test_missing_currency_is_assumed_and_stated():
    result = compare(product("a"), currency=None, budget_max=1200)
    assert result.currency == "USD"
    assert "assumed" in result.warnings[0]


def test_no_currency_warning_without_a_budget():
    assert compare(product("a"), currency=None).warnings == []


# --- Budget ---


def test_budget_compares_converted_prices():
    # 900 JOD looks cheaper than 1200, but it is about 1269 USD.
    result = compare(product("jod", 900, "JOD"), product("usd", 1100), budget_max=1200)
    assert ids(result) == ["usd"]
    assert [(e.product.source_id, e.reason) for e in result.excluded] == [("jod", "over budget")]


def test_budget_limits_are_included():
    result = compare(product("a", 500), product("b", 1000), product("c", 499),
                     budget_min=500, budget_max=1000)
    assert sorted(ids(result)) == ["a", "b"]
    assert result.excluded[0].reason == "under budget"


# --- Duplicates ---


def test_duplicates_merge_and_the_newest_price_wins():
    old = product("old", 800, age_days=5, model_number="M1")
    new = product("new", 900, age_days=1, model_number="m1")
    result = compare(old, new)
    assert ids(result) == ["new"]
    assert [o.source_id for o in result.products[0].other_offers] == ["old"]
    assert result.products[0].has_price_conflict


def test_an_offer_with_a_price_beats_a_newer_one_without():
    result = compare(product("no-price", None, model_number="M1"),
                     product("priced", 900, age_days=5, model_number="M1"))
    assert ids(result) == ["priced"]
    assert not result.products[0].has_price_conflict


def test_same_price_in_two_currencies_is_not_a_conflict():
    result = compare(product("a", 1000, model_number="M1"),
                     product("b", 709, "JOD", model_number="M1"))
    assert not result.products[0].has_price_conflict


def test_products_without_a_model_number_are_not_merged():
    assert len(ids(compare(product("a", model_number=None), product("b", model_number=None)))) == 2


# --- Stale and missing data ---


@pytest.mark.parametrize("age, stale", [(0, False), (7, False), (8, True)])
def test_price_older_than_seven_days_is_stale(age, stale):
    assert compare(product("a", age_days=age)).products[0].is_stale is stale


def test_unknown_price_is_kept_but_always_last():
    bad_but_priced = product("priced", 1200, availability="out_of_stock", age_days=30)
    result = compare(product("no-price", None), bad_but_priced, budget_max=1200, keywords=["no-price"])
    assert ids(result) == ["priced", "no-price"]


def test_unknown_date_and_unknown_currency_are_flagged():
    p = compare(product("a", currency="XYZ", age_days=None)).products[0]
    assert {"price_updated_at", "price_converted"} <= set(p.missing_fields)


# --- Ranking ---


def test_weights_add_up_to_one():
    assert sum(RANK_WEIGHTS.values()) == pytest.approx(1)


@pytest.mark.parametrize(
    "better, worse",
    [
        ({"price": 800}, {"price": 1000}),
        ({"availability": "in_stock"}, {"availability": None}),
        ({"availability": None}, {"availability": "out_of_stock"}),
        ({"age_days": 1}, {"age_days": 30}),
        ({"missing_fields": []}, {"missing_fields": ["specs.gpu"]}),
        ({"name": "Gaming laptop"}, {"name": "Laptop"}),
    ],
    ids=["price", "in-stock", "unknown-stock", "freshness", "spec-match", "keyword-match"],
)
def test_each_criterion_changes_the_rank(better, worse):
    # "a" would win a tie, so "b" can only be first if the criterion works.
    result = compare(product("a", **worse), product("b", **better),
                     keywords=["gaming"], specs={"gpu": "RX-70"})
    assert ids(result) == ["b", "a"]
    assert [p.rank for p in result.products] == [1, 2]


def test_score_can_be_explained_from_its_parts():
    result = compare(product("cheap", 800), product("dear", 1000, availability="out_of_stock"))
    cheap, dear = result.products
    assert cheap.score == 1
    assert dear.score_parts == {"price": 0.8, "match": 1, "availability": 0, "freshness": 1}
    assert dear.score == 0.72  # 0.4 * 0.8 for price + 0.3 for match + 0.1 for freshness


def test_no_products_is_an_empty_comparison():
    result = compare()
    assert result.products == [] and result.excluded == []
