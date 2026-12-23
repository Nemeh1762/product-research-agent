from datetime import timedelta, timezone

from sqlmodel import Session, SQLModel, create_engine, select

from app.db import load_seed_catalog
from app.models import CatalogItem, utc_now


def make_session() -> Session:
    engine = create_engine("sqlite://")  # in-memory database, fresh for each test
    SQLModel.metadata.create_all(engine)
    return Session(engine)


def test_seed_catalog_loads_and_has_hard_cases():
    with make_session() as session:
        count = load_seed_catalog(session)
        items = session.exec(select(CatalogItem)).all()

    assert count == len(items) >= 40
    assert len({i.category for i in items}) == 5
    assert {i.currency for i in items} == {"USD", "SAR", "JOD"}
    # The catalog must contain the cases the brief asks us to handle:
    assert any(i.price is None for i in items), "needs a missing-price case"
    assert any(i.availability is None for i in items), "needs an unknown-availability case"
    model_numbers = [i.model_number for i in items]
    assert len(model_numbers) > len(set(model_numbers)), "needs duplicates across stores"


def test_loading_again_updates_the_dates_and_adds_no_copies():
    with make_session() as session:
        count = load_seed_catalog(session)
        item = session.get(CatalogItem, "seed-001")
        item.price_updated_at = utc_now() - timedelta(days=365)  # as if loaded long ago
        session.commit()

        load_seed_catalog(session)
        items = session.exec(select(CatalogItem)).all()

        assert len(items) == count
        ages = {(utc_now() - i.price_updated_at.replace(tzinfo=timezone.utc)).days for i in items}
        assert min(ages) == 0 and max(ages) == 30  # fresh and stale prices, whatever today is
