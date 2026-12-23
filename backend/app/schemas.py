"""Pydantic schemas: the shapes of data that enter and leave the system.

`SearchRequest` is what the LLM must produce from the user's free text.
If the LLM returns anything that does not match it, validation fails and we
never pass bad data to the tools.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator

SpecValue = str | int | float | bool
Currency = Literal["USD", "JOD", "SAR", "AED", "EUR"]


class SearchRequest(BaseModel):
    category: str = Field(min_length=1, description="e.g. laptop, phone, headphones")
    keywords: list[str] = Field(default_factory=list)
    budget_min: float | None = Field(default=None, ge=0)
    budget_max: float | None = Field(default=None, ge=0)
    currency: Currency | None = None
    specs: dict[str, SpecValue] = Field(default_factory=dict)
    language: Literal["ar", "en"] = "en"
    # Anything the LLM was unsure about, e.g. "budget has no currency".
    ambiguities: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_budget(self) -> "SearchRequest":
        if (
            self.budget_min is not None
            and self.budget_max is not None
            and self.budget_min > self.budget_max
        ):
            raise ValueError("budget_min cannot be greater than budget_max")
        return self


class SearchQuery(BaseModel):
    """What the dashboard sends to POST /api/search."""

    query: str = Field(min_length=2, max_length=500)


class FoundProduct(BaseModel):
    """One product, in the same shape whichever source it came from."""

    source: str                                # "dummyjson" / "seed"
    source_id: str
    name: str
    brand: str | None = None
    category: str
    price: float | None = None                 # None = not provided
    currency: str | None = None
    availability: str | None = None            # None = not provided
    url: str
    retrieved_at: datetime
    price_updated_at: datetime | None = None
    specs: dict[str, SpecValue] = Field(default_factory=dict)
    model_number: str | None = None
    # What the source did not tell us, e.g. ["price", "specs.gpu"].
    missing_fields: list[str] = Field(default_factory=list)


class ComparedProduct(FoundProduct):
    """A product after compare_products has converted, checked and scored it."""

    price_converted: float | None = None       # in Comparison.currency
    is_stale: bool = False                     # the price is too old to trust
    has_price_conflict: bool = False           # other offers have a different price
    other_offers: list[FoundProduct] = Field(default_factory=list)
    score: float = 0
    score_parts: dict[str, float] = Field(default_factory=dict)  # 0 to 1 per criterion
    rank: int | None = None


class ExcludedProduct(BaseModel):
    product: ComparedProduct
    reason: str                                # "over budget" / "under budget"


class Comparison(BaseModel):
    currency: str                              # every price_converted is in this
    rates_date: str
    weights: dict[str, float]                  # how much each score part counts
    products: list[ComparedProduct]            # best first
    excluded: list[ExcludedProduct]
    warnings: list[str]


class Claim(BaseModel):
    """One sentence of the recommendation, with the products it is based on."""

    text: str
    cites: list[int]                           # ranks in Comparison.products


class Recommendation(BaseModel):
    winner_rank: int                           # chosen by our code, never by the LLM
    headline: str
    claims: list[Claim]
    cautions: list[str]                        # what the user should check before buying
    written_by: Literal["llm", "template"]     # who wrote the claims


class TraceStep(BaseModel):
    """One step of the agent, as the dashboard shows it."""

    step: int
    tool: str
    status: str                                # ok / error / rejected
    reason: str = ""                           # why the planner chose it
    summary: str | None = None                 # e.g. "8 products", never product names
    error: str | None = None
    duration_ms: int | None = None


class SearchResponse(BaseModel):
    """What POST /api/search returns, and what the history gives back later."""

    search_id: int
    query: str
    created_at: datetime
    status: str                                # done / failed / needs_clarification
    request: SearchRequest | None = None
    comparison: Comparison | None = None
    recommendation: Recommendation | None = None  # None when nothing matched
    warnings: list[str] = Field(default_factory=list)
    trace: list[TraceStep] = Field(default_factory=list)
    latency_ms: int | None = None
    model: str | None = None
    prompt_version: str | None = None
    tokens_in: int = 0
    tokens_out: int = 0
    est_cost_usd: float | None = None          # at paid prices; the free tier costs nothing


class SearchSummary(BaseModel):
    """One line of the search history."""

    search_id: int
    query: str
    created_at: datetime
    status: str
    category: str | None = None
    headline: str | None = None                # the recommendation, in one line
    result_count: int = 0
