"""Currency conversion with a fixed, dated rate table.

A fixed table keeps results repeatable and works offline. To update it, change
the numbers AND the date.
"""

RATES_DATE = "2026-12-10"

# How much 1 US dollar is worth. JOD, SAR and AED are pegged to the dollar, so they
# do not move. EUR is the European Central Bank rate on RATES_DATE.
PER_USD = {"USD": 1.0, "JOD": 0.709, "SAR": 3.75, "AED": 3.6725, "EUR": 0.9212}


def convert(amount: float | None, source: str | None, target: str) -> float | None:
    """Convert through dollars. Returns None if the price or currency is unknown."""
    if amount is None or source not in PER_USD or target not in PER_USD:
        return None
    return round(amount / PER_USD[source] * PER_USD[target], 2)
