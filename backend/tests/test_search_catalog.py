from datetime import datetime, timezone

import pytest
from pydantic import ValidationError
from sqlmodel import Session, SQLModel, create_engine

from app.db import load_seed_catalog
from app.models import CatalogItem
from app.tools import search_catalog as tool
from app.tools.search_catalog import SearchCatalogArgs, search_catalog
from app.tools.spec_filter import SpecCheck


@pytest.fixture
def session():
    engine = create_engine("sqlite://")  # in-memory database, fresh for each test
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        load_seed_catalog(session)
        yield session


@pytest.fixture
def any_specs(monkeypatch):
    """Replace check_specs with one that accepts everything, to test the rest alone."""
    monkeypatch.setattr(tool, "check_specs", lambda specs, wanted: SpecCheck(True, []))


# --- Everything except the spec filter ---


def test_returns_only_the_category_labelled_as_seed(session, any_specs):
    found = search_catalog(SearchCatalogArgs(category=" Laptop "), session)
    assert len(found) == 12
    assert {p.category for p in found} == {"laptop"}
    assert {p.source for p in found} == {"seed"}


def test_unknown_category_is_an_empty_list(session, any_specs):
    assert search_catalog(SearchCatalogArgs(category="unknown"), session) == []


def test_keywords_sort_but_never_remove(session, any_specs):
    args = SearchCatalogArgs(category="laptop", keywords=["gaming", "KESTREL"])
    found = search_catalog(args, session)
    assert len(found) == 12
    assert [p.brand for p in found[:3]] == ["Kestrel"] * 3


def test_missing_price_is_kept_and_flagged(session, any_specs):
    found = search_catalog(SearchCatalogArgs(category="laptop"), session)
    product = next(p for p in found if p.source_id == "seed-011")
    assert product.price is None
    assert "price" in product.missing_fields


def test_price_date_keeps_its_timezone(any_specs):
    engine = create_engine("sqlite://")
    SQLModel.metadata.create_all(engine)
    date = datetime(2026, 12, 1, tzinfo=timezone.utc)
    with Session(engine) as session:
        session.add(CatalogItem(id="x", name="X", brand="X", category="laptop",
                                currency="USD", url="https://example.com", price_updated_at=date))
        session.commit()
        session.expire_all()  # force a real read from SQLite
        assert search_catalog(SearchCatalogArgs(category="laptop"), session)[0].price_updated_at == date


def test_arguments_not_in_the_schema_are_rejected():
    with pytest.raises(ValidationError):
        SearchCatalogArgs(category="laptop", sql="DROP TABLE catalogitem")


# --- With the real spec filter ---


def test_spec_filter_keeps_the_eight_laptops_with_16_gb(session):
    found = search_catalog(SearchCatalogArgs(category="laptop", specs={"ram_gb_min": 16}), session)
    assert len(found) == 8


def test_no_match_is_an_empty_list(session):
    assert search_catalog(SearchCatalogArgs(category="laptop", specs={"ram_gb_min": 64}), session) == []


def test_unknown_spec_is_flagged(session):
    found = search_catalog(SearchCatalogArgs(category="laptop", specs={"gpu": "RX-70"}), session)
    no_gpu = next(p for p in found if p.source_id == "seed-001")
    assert "specs.gpu" in no_gpu.missing_fields
