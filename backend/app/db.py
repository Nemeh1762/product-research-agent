"""Database connection and seeding.

SQLite is one file (data/app.db). To move to PostgreSQL later, only
DATABASE_URL in .env changes.
"""

import json
from datetime import datetime
from pathlib import Path

from sqlmodel import Session, SQLModel, create_engine, select

from app.config import settings
from app.models import CatalogItem

SEED_FILE = Path(__file__).parent.parent / "data" / "seed_catalog.json"

# check_same_thread=False lets FastAPI use the SQLite connection from different threads.
engine = create_engine(settings.database_url, connect_args={"check_same_thread": False})


def init_db() -> None:
    """Create tables if missing, then load the seed catalog once."""
    Path("data").mkdir(exist_ok=True)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        if session.exec(select(CatalogItem)).first() is None:
            load_seed_catalog(session)


def load_seed_catalog(session: Session, path: Path = SEED_FILE) -> int:
    items = json.loads(path.read_text(encoding="utf-8"))
    for raw in items:
        if raw.get("price_updated_at"):
            raw["price_updated_at"] = datetime.fromisoformat(raw["price_updated_at"])
        session.add(CatalogItem(**raw))
    session.commit()
    return len(items)


def get_session():
    """FastAPI dependency: one session per request."""
    with Session(engine) as session:
        yield session
