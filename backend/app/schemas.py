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

    source: str                                # "seed" / "bestbuy" / "ebay"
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
