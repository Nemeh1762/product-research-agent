"""Database connection and seeding.

SQLite is one file (data/app.db). To move to PostgreSQL later, only
DATABASE_URL in .env changes.
"""

import json
from datetime import timedelta
from pathlib import Path

from sqlmodel import Session, SQLModel, create_engine

from app.config import settings
from app.models import CatalogItem, utc_now

SEED_FILE = Path(__file__).parent.parent / "data" / "seed_catalog.json"

# check_same_thread=False lets FastAPI use the SQLite connection from different threads.
engine = create_engine(settings.database_url, connect_args={"check_same_thread": False})


def init_db() -> None:
    """Create tables if missing, then load the seed catalog."""
    Path("data").mkdir(exist_ok=True)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        load_seed_catalog(session)


def load_seed_catalog(session: Session, path: Path = SEED_FILE) -> int:
    """Insert or update every seed item. Runs at each start.

    The file stores how old each price is, not a date. The products are fictional, and
    fixed dates would make every price stale a week after the file was written.
    """
    now = utc_now()
    items = json.loads(path.read_text(encoding="utf-8"))
    for raw in items:
        age = timedelta(days=raw.pop("price_age_days"))
        session.merge(CatalogItem(**raw, price_updated_at=now - age))  # merge = insert or update
    session.commit()
    return len(items)


def get_session():
    """FastAPI dependency: one session per request."""
    with Session(engine) as session:
        yield session
