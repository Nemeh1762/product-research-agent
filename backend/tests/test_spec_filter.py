"""The specification for check_specs."""

import pytest

from app.tools.spec_filter import check_specs

LAPTOP = {"ram_gb": 16, "weight_kg": 1.3, "cpu": "Z7"}


@pytest.mark.parametrize(
    "wanted, expected",
    [
        ({}, True),
        ({"ram_gb_min": 8}, True),
        ({"ram_gb_min": 16}, True),      # "at least 16" includes 16
        ({"ram_gb_min": 32}, False),
        ({"weight_kg_max": 2}, True),
        ({"weight_kg_max": 1.3}, True),  # "at most 1.3" includes 1.3
        ({"weight_kg_max": 1}, False),
        ({"cpu": "Z7"}, True),
        ({"cpu": "z7"}, True),           # upper/lower case does not matter
        ({"cpu": "O9"}, False),
        ({"ram_gb": 16}, True),          # no _min/_max: must be equal
        ({"ram_gb": 32}, False),
    ],
)
def test_one_spec(wanted, expected):
    assert check_specs(LAPTOP, wanted) == (expected, [])


def test_every_wanted_spec_must_fit():
    assert check_specs(LAPTOP, {"ram_gb_min": 16, "weight_kg_max": 2}).matches
    assert not check_specs(LAPTOP, {"ram_gb_min": 16, "weight_kg_max": 1}).matches


@pytest.mark.parametrize("wanted", [{"gpu": "RX-70"}, {"gpu_min": 8}, {"gpu_max": 8}])
def test_missing_spec_is_kept_and_reported(wanted):
    assert check_specs(LAPTOP, wanted) == (True, ["gpu"])


@pytest.mark.parametrize("wanted", [{"gpu": "RX-70", "ram_gb_min": 32}, {"ram_gb_min": 32, "gpu": "RX-70"}])
def test_missing_spec_does_not_hide_a_real_failure(wanted):
    assert not check_specs(LAPTOP, wanted).matches


def test_false_and_zero_are_real_values_not_missing():
    headphones = {"anc": False, "battery_h": 0}
    assert check_specs(headphones, {"anc": True}) == (False, [])
    assert check_specs(headphones, {"anc": False}) == (True, [])
    assert check_specs(headphones, {"battery_h_min": 10}) == (False, [])


def test_values_that_cannot_be_compared_count_as_missing():
    # The LLM wrote the wanted value, so it can be anything. It must not crash us.
    assert check_specs(LAPTOP, {"ram_gb_min": "a lot"}) == (True, ["ram_gb"])
    assert check_specs(LAPTOP, {"ram_gb": "a lot"}) == (True, ["ram_gb"])
    # Comparing text would be alphabetical, where "900" is bigger than "1000".
    assert check_specs({"model": "1000"}, {"model_min": "900"}) == (True, ["model"])
