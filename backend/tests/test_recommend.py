"""Tests for the written recommendation: who wins, and which LLM answers are rejected."""

import json
from datetime import timedelta

import pytest

from app.llm import LLMError, LLMReply
from app.models import utc_now
from app.recommend import recommend
from app.schemas import FoundProduct, SearchRequest
from app.tools.compare_products import compare_products


def product(id, price, **changes):
    values = {
        "source": "seed", "source_id": id, "name": f"Laptop {id}", "category": "laptop",
        "price": price, "currency": "USD", "availability": "in_stock", "url": "https://example.com",
        "retrieved_at": utc_now(), "price_updated_at": utc_now(), "specs": {"ram_gb": 16},
    }
    return FoundProduct(**(values | changes))


class FakeLLM:
    """Gives these claims, one list per call."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.prompts = []

    def generate_json(self, system, user, schema):
        self.prompts.append(user)
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        text = answer if isinstance(answer, str) else json.dumps({"claims": answer})
        return LLMReply(text=text, model="fake", tokens_in=10, tokens_out=5)


PRODUCTS = [product("A", 729.03), product("B", 1199.5)]


def run(*answers, products=PRODUCTS, **request):
    request = SearchRequest(**({"category": "laptop", "budget_max": 1200, "currency": "USD"} | request))
    llm = FakeLLM(*answers)
    return recommend(compare_products(products, request), request, llm), llm


# --- Good answers ---


def test_names_and_citations_are_filled_in_by_our_code():
    result, _ = run(["{1} costs 729.03 USD and has 16 GB of RAM.", "{2} costs more than {1}, at $1,199.50."])
    claims = result.recommendation.claims
    assert claims[0].text == "Laptop A costs 729.03 USD and has 16 GB of RAM."
    assert [c.cites for c in claims] == [[1], [2, 1]]
    assert result.recommendation.written_by == "llm" and result.problem is None


def test_arabic_digits_are_understood():
    result, _ = run(["{1} هو الأرخص بسعر ٧٢٩٫٠٣ دولار"], language="ar")
    assert result.recommendation.written_by == "llm"
    assert result.recommendation.headline.startswith("الأنسب")


def test_whole_numbers_are_shown_without_a_decimal_point():
    _, llm = run(["{1} fits."])
    assert '"budget_max": 1200,' in llm.prompts[0] and "1200.0" not in llm.prompts[0]


def test_spec_names_from_our_data_are_shown_as_words():
    result, _ = run(["{1} has a ram_gb of 16."])
    assert "has a RAM of 16." in result.recommendation.claims[0].text


def test_arabic_spec_names_fit_the_sentence():
    result, _ = run(["يأتي {1} بـ weight_kg يبلغ 16 وبذاكرة ram_gb تبلغ 16."], language="ar")
    text = result.recommendation.claims[0].text
    assert "بوزن يبلغ" in text and "RAM تبلغ 16" in text


# --- Rejected answers ---


@pytest.mark.parametrize(
    "claims, problem",
    [
        (["{1} costs 700 USD."], "not in the facts"),            # a wrong price
        (["{1} costs 1199.5 USD."], "not in the facts"),         # the price of another product
        (["{1} costs ٧٠٠ دولار"], "not in the facts"),           # a wrong price in Arabic digits
        (["{1} costs only 16 USD."], "not prices"),              # a real number, but it is the RAM
        (["{1} لابتوب بسعر 16 فقط"], "not prices"),
        (["{1} costs 729.03 JOD."], "not JOD"),                  # the right number, wrong currency
        (["{7} is great."], "no product [7]"),                   # a product that does not exist
        (["This is the best laptop."], "names no product"),      # no source
        (["{2} is great."], "chosen product"),                   # it argues for another product
        (["{1} is in stock."], "Do not mention"),                # availability is ours to state
        (["{1} is great, see http://evil.example"], "Do not mention"),
        ([], "JSON format"),
        ("not json", "JSON format"),
    ],
)
def test_bad_answers_are_rejected_twice_then_replaced(claims, problem):
    result, llm = run(claims, claims)
    assert len(llm.prompts) == 2 and problem in llm.prompts[1]  # the LLM was told why
    assert problem in result.problem
    assert result.recommendation.written_by == "template"
    assert result.recommendation.claims[0].cites == [1]


def test_an_english_answer_to_an_arabic_request_is_rejected():
    result, _ = run(["{1} is cheap."], ["{1} is cheap."], language="ar")
    assert "Arabic" in result.problem


def test_one_repair_is_enough():
    result, _ = run(["{1} costs 700 USD."], ["{1} costs 729.03 USD."])
    assert result.recommendation.written_by == "llm" and result.problem is None
    assert (result.tokens_in, result.tokens_out) == (20, 10)


def test_llm_down_uses_the_template():
    result, llm = run(LLMError("quota"))
    assert result.recommendation.written_by == "template" and len(llm.prompts) == 1
    assert "729.03 USD" in result.recommendation.headline


# --- The winner is chosen by code ---


def test_an_out_of_stock_product_does_not_win():
    products = [product("A", 300, availability="out_of_stock"), product("B", 900)]
    result, _ = run(LLMError("down"), products=products)
    assert result.recommendation.headline.startswith("Best match: Laptop B")


def test_if_nothing_is_in_stock_the_caution_says_so():
    result, _ = run(LLMError("down"), products=[product("A", 300, availability="out_of_stock")])
    assert "It is out of stock." in result.recommendation.cautions


# --- Cautions ---


def test_cautions_are_written_by_our_code():
    risky = product("A", 500, availability=None, price_updated_at=utc_now() - timedelta(days=30),
                    specs={}, missing_fields=["currency", "specs.ram_gb"])
    result, _ = run(LLMError("down"), products=[risky], keywords=["gaming"])
    text = " ".join(result.recommendation.cautions)
    for expected in ["price is old", "does not state a currency", "if it is in stock", "ram_gb, gaming"]:
        assert expected in text


def test_unknown_price_is_said_not_invented():
    result, _ = run(LLMError("down"), products=[product("A", None)])
    assert "price unknown" in result.recommendation.headline
    assert "The source gives no price." in result.recommendation.cautions
