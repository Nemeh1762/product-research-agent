"""Tool: merge, convert, filter by budget and rank the products that were found.

Plain Python, no LLM, so the LLM can never change a price or a rank.
The ranking weights are in config.py.
"""

from datetime import datetime, timedelta

from app.config import RANK_WEIGHTS, settings
from app.currency import RATES_DATE, convert
from app.models import utc_now
from app.schemas import ComparedProduct, Comparison, ExcludedProduct, FoundProduct, SearchRequest
from app.tools.search_catalog import count_keywords

DEFAULT_CURRENCY = "USD"


def compare_products(
    products: list[FoundProduct],
    request: SearchRequest,
    now: datetime | None = None,  # tests pass a fixed date
) -> Comparison:
    now = now or utc_now()
    currency = request.currency or DEFAULT_CURRENCY
    warnings = []
    if request.currency is None and has_budget(request):
        warnings.append(f"No currency was given, so the budget was assumed to be in {currency}.")

    # 1. Merge offers for the same product, converting and checking each one.
    compared = [merge_offers(group, currency, now) for group in group_offers(products)]

    # 2. Filter by budget.
    kept, excluded = [], []
    for product in compared:
        reason = budget_problem(product.price_converted, request)
        if reason:
            excluded.append(ExcludedProduct(product=product, reason=reason))
        else:
            kept.append(product)

    # 3. Score. The price score compares each price with the cheapest one.
    prices = [p.price_converted for p in kept if p.price_converted is not None]
    for product in kept:
        product.score_parts = {
            "price": price_score(product.price_converted, prices),
            "match": match_score(product, request),
            "availability": availability_score(product.availability),
            "freshness": freshness_score(product),
        }
        total = sum(RANK_WEIGHTS[name] * part for name, part in product.score_parts.items())
        product.score = round(total, 3)

    # 4. Rank: priced products first, then the highest score, then by id to break ties.
    kept.sort(key=lambda p: (p.price_converted is None, -p.score, p.source, p.source_id))
    for rank, product in enumerate(kept, start=1):
        product.rank = rank

    return Comparison(
        currency=currency,
        rates_date=RATES_DATE,
        weights=RANK_WEIGHTS,
        products=kept,
        excluded=excluded,
        warnings=warnings,
    )


# --- Step 1: merging offers ---


def group_offers(products: list[FoundProduct]) -> list[list[FoundProduct]]:
    """Put offers with the same model number together."""
    groups: dict[str, list[FoundProduct]] = {}
    for product in products:
        # Without a model number we cannot be sure, so the product stays on its own.
        key = (product.model_number or f"{product.source}:{product.source_id}").strip().upper()
        groups.setdefault(key, []).append(product)
    return list(groups.values())


def merge_offers(offers: list[FoundProduct], currency: str, now: datetime) -> ComparedProduct:
    """Use the newest offer that has a price. Keep the others visible."""

    def newest_priced_first(offer: FoundProduct):
        has_price = convert(offer.price, offer.currency, currency) is not None
        date = offer.price_updated_at
        return (has_price, date is not None, date.timestamp() if date else 0)

    main, *others = sorted(offers, key=newest_priced_first, reverse=True)

    price = convert(main.price, main.currency, currency)
    other_prices = [convert(o.price, o.currency, currency) for o in others]
    updated_at = main.price_updated_at
    max_age = timedelta(days=settings.stale_after_days)

    product = ComparedProduct(
        **main.model_dump(),
        price_converted=price,
        is_stale=updated_at is not None and now - updated_at > max_age,
        # Ignore tiny differences, which are only rounding from the conversion.
        has_price_conflict=any(
            p is not None and price is not None and abs(p - price) > 0.01 * price
            for p in other_prices
        ),
        other_offers=others,
    )
    if updated_at is None:
        product.missing_fields.append("price_updated_at")
    if main.price is not None and price is None:
        product.missing_fields.append("price_converted")  # a currency we have no rate for
    return product


# --- Step 2: budget ---


def has_budget(request: SearchRequest) -> bool:
    return request.budget_min is not None or request.budget_max is not None


def budget_problem(price: float | None, request: SearchRequest) -> str | None:
    """Why the price does not fit, or None if it fits or is unknown."""
    if price is None:
        return None
    if request.budget_max is not None and price > request.budget_max:
        return "over budget"
    if request.budget_min is not None and price < request.budget_min:
        return "under budget"
    return None


# --- Step 3: one function per ranking criterion, each returns 0 (worst) to 1 (best) ---


def price_score(price: float | None, all_prices: list[float]) -> float:
    if price is None:
        return 0
    if price == 0:
        return 1  # nothing is cheaper, and we must not divide by zero
    return round(min(all_prices) / price, 3)  # twice the cheapest price scores 0.5


def match_score(product: FoundProduct, request: SearchRequest) -> float:
    """The share of the requested keywords and specs that we could confirm."""
    wanted = len(request.keywords) + len(request.specs)
    if wanted == 0:
        return 1
    # The search tools already dropped proven failures, so a spec is confirmed or missing.
    missing_specs = sum(field.startswith("specs.") for field in product.missing_fields)
    confirmed_specs = max(0, len(request.specs) - missing_specs)
    return round((count_keywords(product, request.keywords) + confirmed_specs) / wanted, 3)


def availability_score(availability: str | None) -> float:
    return {"in_stock": 1, None: 0.5}.get(availability, 0)


def freshness_score(product: ComparedProduct) -> float:
    return 0 if product.is_stale or product.price_updated_at is None else 1
