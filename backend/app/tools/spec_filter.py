"""Decides whether one product has the specs the user asked for."""

from typing import NamedTuple

from app.schemas import SpecValue


class SpecCheck(NamedTuple):
    matches: bool       # False only if the data PROVES the product does not fit
    missing: list[str]  # specs we could not check, e.g. ["gpu"]


def check_specs(
    product_specs: dict[str, SpecValue], wanted: dict[str, SpecValue]
) -> SpecCheck:
    """Compare a product's specs with the wanted ones.

    Example:
        check_specs({"ram_gb": 32}, {"ram_gb_min": 16})  ->  SpecCheck(True, [])

    Rules:
    1. "ram_gb_min": 16 means the product's "ram_gb" must be at least 16 (16 fits).
    2. "weight_kg_max": 2 means the product's "weight_kg" must be at most 2 (2 fits).
    3. Any other name must be equal. Ignore upper/lower case in text: "ips" = "IPS".
    4. If the product does not have the spec, it still fits, but put the spec's name
       in `missing` WITHOUT _min / _max: "ram_gb", not "ram_gb_min".
    5. If the two values cannot be compared (16 and "a lot"), treat it as rule 4.
    6. The product must pass every wanted spec. One proven failure is enough to drop it.
    """
    matches = True
    missing = []

    for name, wanted_value in wanted.items():
        spec = name.removesuffix("_min").removesuffix("_max")

        if spec not in product_specs:
            missing.append(spec)
            continue

        actual = product_specs[spec]
        actual_is_text = isinstance(actual, str)
        wanted_is_text = isinstance(wanted_value, str)
        is_range = name != spec  # the name ended in _min or _max

        # Text and number cannot be compared, and text has no "at least" / "at most".
        if actual_is_text != wanted_is_text or (is_range and actual_is_text):
            missing.append(spec)
            continue

        if name.endswith("_min"):
            fits = actual >= wanted_value
        elif name.endswith("_max"):
            fits = actual <= wanted_value
        elif actual_is_text:
            fits = actual.lower() == wanted_value.lower()
        else:
            fits = actual == wanted_value

        if not fits:
            matches = False

    return SpecCheck(matches, missing)
