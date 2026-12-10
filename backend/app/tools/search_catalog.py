"""Tool: search our own seeded catalog.

Plain Python, no LLM. A product is dropped only when the data proves it does not
match. Anything unknown is kept and listed in `missing_fields`.

Budget is NOT checked here: prices are in several currencies, so that has to wait
until compare_products has converted them.
"""

from datetime import timezone

from pydantic import BaseModel, ConfigDict, Field
from sqlmodel import Session, select

from app.models import CatalogItem, utc_now
from app.schemas import FoundProduct, SpecValue
from app.tools.spec_filter import check_specs


class SearchCatalogArgs(BaseModel):
    """What the LLM may pass to this tool. Unknown arguments are rejected."""

    model_config = ConfigDict(extra="forbid")

    category: str = Field(min_length=1)
    keywords: list[str] = Field(default_factory=list)
    specs: dict[str, SpecValue] = Field(default_factory=dict)


def search_catalog(args: SearchCatalogArgs, session: Session) -> list[FoundProduct]:
    # 1. Filter by category, in the database.
    query = (
        select(CatalogItem)
        .where(CatalogItem.category == args.category.strip().lower())
        .order_by(CatalogItem.id)
    )

    # 2. Filter by specs, in Python, because specs are stored as JSON.
    found = []
    for item in session.exec(query):
        check = check_specs(item.specs, args.specs)
        if check.matches:
            found.append(to_found_product(item, check.missing))

    # 3. Most keyword matches first. Keywords only sort, they never remove a product.
    found.sort(key=lambda product: count_keywords(product, args.keywords), reverse=True)
    return found


def to_found_product(item: CatalogItem, missing_specs: list[str]) -> FoundProduct:
    missing = [name for name in ("price", "availability") if getattr(item, name) is None]
    missing += [f"specs.{name}" for name in missing_specs]

    # SQLite forgets the timezone. Our dates are UTC, so put it back.
    updated_at = item.price_updated_at
    if updated_at and updated_at.tzinfo is None:
        updated_at = updated_at.replace(tzinfo=timezone.utc)

    return FoundProduct(
        source="seed",
        source_id=item.id,
        name=item.name,
        brand=item.brand,
        category=item.category,
        price=item.price,
        currency=item.currency,
        availability=item.availability,
        url=item.url,
        retrieved_at=utc_now(),
        price_updated_at=updated_at,
        specs=item.specs,
        model_number=item.model_number,
        missing_fields=missing,
    )


def count_keywords(product: FoundProduct, keywords: list[str]) -> int:
    text = " ".join([product.name, *map(str, product.specs.values())]).lower()
    return sum(keyword.lower() in text for keyword in keywords)
