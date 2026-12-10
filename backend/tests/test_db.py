from sqlmodel import Session, SQLModel, create_engine, select

from app.db import load_seed_catalog
from app.models import CatalogItem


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
