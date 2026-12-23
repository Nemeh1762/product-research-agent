"""Tool: search the live product API (DummyJSON: free, no key).

The network call is real, but DummyJSON's products are SAMPLE data, not real shop
prices. Every result is labelled source="dummyjson".

To use another shop, change only this file: it must return FoundProduct items, and
raise SourceUnavailable when the source fails.
"""

from datetime import datetime

import httpx
from pydantic import BaseModel, Field, ValidationError

from app.config import settings
from app.models import utc_now
from app.retry import DEFAULT_WAIT, with_retries
from app.schemas import FoundProduct
from app.tools.search_catalog import SearchCatalogArgs, count_keywords
from app.tools.spec_filter import check_specs

PRODUCT_PAGE = "https://dummyjson.com/products"
FIELDS = "title,brand,category,price,availabilityStatus,tags,meta"

# DummyJSON never states a currency, so this is an assumption. It is flagged in
# every result ("currency" in missing_fields).
ASSUMED_CURRENCY = "USD"

# Our category -> DummyJSON's word, where they differ. ("phone" also finds phone cases.)
SEARCH_WORDS = {"phone": "smartphone"}

AVAILABILITY = {"In Stock": "in_stock", "Low Stock": "in_stock", "Out of Stock": "out_of_stock"}


class SourceUnavailable(Exception):
    """The source failed. Not the same as "no match", which is an empty list."""


class SearchLiveArgs(SearchCatalogArgs):
    """Same arguments as search_catalog: category, keywords, specs."""


# --- The parts of a DummyJSON reply we use. Pydantic rejects anything malformed. ---


class RawMeta(BaseModel):
    updatedAt: datetime | None = None


class RawProduct(BaseModel):
    id: int
    title: str
    category: str
    brand: str | None = None
    price: float | None = None
    availabilityStatus: str | None = None
    tags: list[str] = Field(default_factory=list)
    meta: RawMeta = Field(default_factory=RawMeta)


class RawReply(BaseModel):
    products: list[RawProduct]


def search_live_api(
    args: SearchLiveArgs,
    transport: httpx.BaseTransport | None = None,  # tests replace the network here
    wait=DEFAULT_WAIT,  # tests skip the waiting
) -> list[FoundProduct]:
    category = args.category.strip().lower()
    word = SEARCH_WORDS.get(category, category)

    # 1. Ask the API.
    products = fetch(word, transport, wait)

    found = []
    for raw in products:
        # 2. The API also finds products that only mention the word. Drop those.
        labels = [raw.category, *raw.tags]
        if not any(word in label.lower() for label in labels):
            continue

        # 3. Convert to our format. DummyJSON gives no specs, so all wanted ones are missing.
        check = check_specs({}, args.specs)
        found.append(to_found_product(raw, category, check.missing))

    # 4. Most keyword matches first, as in search_catalog.
    found.sort(key=lambda product: count_keywords(product, args.keywords), reverse=True)
    return found


def fetch(word: str, transport: httpx.BaseTransport | None, wait) -> list[RawProduct]:
    with httpx.Client(timeout=settings.tool_timeout_seconds, transport=transport) as client:

        def get_once() -> RawReply:
            # limit=0 means "all results".
            params = {"q": word, "limit": 0, "select": FIELDS}
            response = client.get(f"{settings.live_api_url}/search", params=params)
            response.raise_for_status()
            return RawReply.model_validate_json(response.content)

        try:
            return with_retries(get_once, wait=wait).products
        except httpx.TimeoutException as e:
            raise SourceUnavailable("DummyJSON did not answer in time") from e
        except httpx.HTTPStatusError as e:
            raise SourceUnavailable(f"DummyJSON returned HTTP {e.response.status_code}") from e
        except httpx.RequestError as e:
            raise SourceUnavailable("Could not connect to DummyJSON") from e
        except ValidationError as e:
            raise SourceUnavailable("DummyJSON returned data we cannot read") from e


def to_found_product(raw: RawProduct, category: str, missing_specs: list[str]) -> FoundProduct:
    availability = AVAILABILITY.get(raw.availabilityStatus)

    missing = ["currency"]
    if raw.price is None:
        missing.append("price")
    if availability is None:
        missing.append("availability")
    missing += [f"specs.{name}" for name in missing_specs]

    return FoundProduct(
        source="dummyjson",
        source_id=str(raw.id),
        name=raw.title,
        brand=raw.brand,
        category=category,
        price=raw.price,
        currency=ASSUMED_CURRENCY,
        availability=availability,
        url=f"{PRODUCT_PAGE}/{raw.id}",
        retrieved_at=utc_now(),
        price_updated_at=raw.meta.updatedAt,  # when the product record last changed
        model_number=None,                    # its "sku" is an internal shop code, not a model number
        missing_fields=missing,
    )
