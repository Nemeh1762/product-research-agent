"""Database tables (SQLModel = SQLAlchemy tables + Pydantic validation in one class).

Six tables:
- CatalogItem:     our own seeded catalog (the second data source)
- Search:          one row per user request, with LLM usage numbers
- ToolCall:        every tool the agent ran (this is the "agent trace")
- Product:         normalised product records found for a search
- RecommendationRow: the final answer, with the product ids it cites
- SavedResponse:   the exact answer the user saw, for the history and the export
"""

from datetime import datetime, timezone

from sqlmodel import JSON, Column, Field, SQLModel


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class CatalogItem(SQLModel, table=True):
    id: str = Field(primary_key=True)          # e.g. "seed-001"
    name: str
    brand: str
    category: str = Field(index=True)
    price: float | None = None                 # None = price not provided
    currency: str
    availability: str | None = None            # "in_stock" / "out_of_stock" / None = unknown
    url: str
    price_updated_at: datetime | None = None
    specs: dict = Field(default_factory=dict, sa_column=Column(JSON))
    model_number: str | None = None            # used to find duplicates across sources


class Search(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    raw_query: str
    language: str | None = None
    parsed_request: dict | None = Field(default=None, sa_column=Column(JSON))
    status: str = "running"                    # running / done / failed / needs_clarification
    created_at: datetime = Field(default_factory=utc_now)
    latency_ms: int | None = None
    model: str | None = None
    prompt_version: str | None = None
    tokens_in: int | None = None
    tokens_out: int | None = None
    est_cost_usd: float | None = None


class ToolCall(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    search_id: int = Field(foreign_key="search.id", index=True)
    step: int
    tool_name: str
    args: dict = Field(default_factory=dict, sa_column=Column(JSON))
    status: str                                # ok / error / timeout / rejected
    attempts: int = 1
    duration_ms: int | None = None
    result_summary: str | None = None
    error: str | None = None


class Product(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    search_id: int = Field(foreign_key="search.id", index=True)
    source: str                                # "dummyjson" / "seed"
    source_id: str
    name: str
    price: float | None = None
    currency: str | None = None
    price_converted: float | None = None       # in the currency the user asked for
    availability: str | None = None
    url: str
    retrieved_at: datetime = Field(default_factory=utc_now)
    price_updated_at: datetime | None = None
    specs: dict = Field(default_factory=dict, sa_column=Column(JSON))
    is_stale: bool = False
    missing_fields: list = Field(default_factory=list, sa_column=Column(JSON))
    score: float | None = None
    rank: int | None = None


class RecommendationRow(SQLModel, table=True):
    __tablename__ = "recommendation"

    id: int | None = Field(default=None, primary_key=True)
    search_id: int = Field(foreign_key="search.id", index=True)
    top_product_id: int | None = Field(default=None, foreign_key="product.id")
    rationale: str
    cited_product_ids: list = Field(default_factory=list, sa_column=Column(JSON))
    warnings: list = Field(default_factory=list, sa_column=Column(JSON))


class SavedResponse(SQLModel, table=True):
    """The full SearchResponse as JSON. The other tables are for queries and reports; this one
    makes an old search open exactly as it looked, even if the ranking rules changed since."""

    search_id: int = Field(foreign_key="search.id", primary_key=True)
    body: dict = Field(sa_column=Column(JSON))
