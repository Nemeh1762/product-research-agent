"""Tests for intent extraction, using a fake LLM with prepared answers.

These prove OUR code handles good and bad answers. They do not measure how well
Gemini understands Arabic: that is the job of the evaluation script (Phase 5).
"""

import json

import pytest

from app.intent import IntentError, extract_intent
from app.llm import LLMError, LLMReply

VALID = json.dumps(
    {
        "category": "laptop",
        "keywords": ["gaming"],
        "budget_max": 1200,
        "currency": "USD",
        "specs": {"ram_gb_min": 16},
        "language": "ar",
    }
)
BAD_BUDGET = '{"category": "laptop", "budget_min": 2000, "budget_max": 1000}'
BAD_CURRENCY = '{"category": "laptop", "currency": "BTC"}'
NOT_JSON = "Sure! Here is a laptop"


class FakeLLM:
    def __init__(self, *answers):
        self.answers = list(answers)
        self.prompts = []

    def generate_json(self, system, user, schema):
        self.prompts.append(user)
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return LLMReply(text=answer, model="fake", tokens_in=10, tokens_out=5)


def test_valid_answer_becomes_a_search_request():
    text = "بدي لابتوب للألعاب تحت 1200 دولار، رام 16"
    llm = FakeLLM(VALID)
    result = extract_intent(text, llm)

    assert llm.prompts == [text]  # Arabic reaches the LLM unchanged, in one call
    assert result.request.category == "laptop"
    assert result.request.budget_max == 1200
    assert result.request.specs == {"ram_gb_min": 16}
    assert result.request.language == "ar"


@pytest.mark.parametrize("bad", [BAD_BUDGET, BAD_CURRENCY, NOT_JSON])
def test_invalid_answer_is_repaired_once(bad):
    llm = FakeLLM(bad, VALID)
    result = extract_intent("gaming laptop", llm)

    assert result.request.budget_max == 1200
    assert "gaming laptop" in llm.prompts[1] and bad in llm.prompts[1]
    assert (result.tokens_in, result.tokens_out) == (20, 10)  # both calls are counted


def test_second_invalid_answer_is_a_clear_error():
    llm = FakeLLM(NOT_JSON, NOT_JSON, VALID)
    with pytest.raises(IntentError):
        extract_intent("gaming laptop", llm)
    assert len(llm.prompts) == 2  # never a third try


def test_connection_failure_is_not_repaired():
    llm = FakeLLM(LLMError("timeout"), VALID)
    with pytest.raises(LLMError):
        extract_intent("gaming laptop", llm)
    assert len(llm.prompts) == 1
