"""Past searches: the list, one full search, and the JSON / CSV export."""

import csv
import io

from sqlmodel import Session, col, select

from app.models import SavedResponse, Search
from app.schemas import SearchResponse, SearchSummary

CSV_COLUMNS = [
    "rank", "name", "source", "price", "currency", "price_converted", "converted_currency",
    "availability", "is_stale", "has_price_conflict", "score", "missing_fields", "specs",
    "url", "retrieved_at", "price_updated_at",
]


def list_searches(session: Session, text: str = "", limit: int = 50) -> list[SearchSummary]:
    """Newest first. `text` filters by the words of the request."""
    query = (
        select(SavedResponse)
        .join(Search)
        .where(col(Search.raw_query).contains(text, autoescape=True))
        .order_by(col(Search.id).desc())
        .limit(limit)
    )
    return [summarize(SearchResponse.model_validate(row.body)) for row in session.exec(query)]


def get_saved(session: Session, search_id: int) -> SearchResponse | None:
    row = session.get(SavedResponse, search_id)
    return SearchResponse.model_validate(row.body) if row else None


def summarize(search: SearchResponse) -> SearchSummary:
    return SearchSummary(
        **search.model_dump(include={"search_id", "query", "created_at", "status"}),
        category=search.request.category if search.request else None,
        headline=search.recommendation.headline if search.recommendation else None,
        result_count=len(search.comparison.products) if search.comparison else 0,
    )


def to_csv(search: SearchResponse) -> str:
    """The comparison table. A search with no results gives only the header row."""
    out = io.StringIO()
    writer = csv.DictWriter(out, CSV_COLUMNS, extrasaction="ignore")
    writer.writeheader()
    for product in search.comparison.products if search.comparison else []:
        row = product.model_dump(mode="json")
        row["converted_currency"] = search.comparison.currency
        row["missing_fields"] = "; ".join(product.missing_fields)
        row["specs"] = "; ".join(f"{name}={value}" for name, value in product.specs.items())
        writer.writerow({name: safe_cell(row[name]) for name in CSV_COLUMNS})
    return "\ufeff" + out.getvalue()  # this mark makes Excel read Arabic correctly


def safe_cell(value):
    """Excel runs text that starts with = + - or @ as a formula. A quote in front stops that."""
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + value
    return value
