"""Tests for the LLM adapter. A fake network is used: no key, no cost, no internet."""

import json

import httpx
import pytest
from tenacity import wait_none

from app.llm import GeminiLLM, LLMError

OK = {
    "candidates": [
        {"finishReason": "STOP", "content": {"parts": [{"text": '{"category": "laptop"}'}]}}
    ],
    "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 5, "thoughtsTokenCount": 3},
}


def make_llm(*answers):
    """An LLM whose network gives these answers in order. Also returns the requests it got."""
    requests, queue = [], list(answers)

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        answer = queue.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    llm = GeminiLLM("secret-key", "test-model", httpx.MockTransport(handler), wait=wait_none())
    return llm, requests


def ask(llm):
    return llm.generate_json("system text", "user text", {"type": "object"})


def test_returns_text_and_token_counts():
    llm, requests = make_llm(httpx.Response(200, json=OK))
    reply = ask(llm)

    assert reply.text == '{"category": "laptop"}'
    assert (reply.tokens_in, reply.tokens_out) == (10, 8)  # thinking tokens count as output
    body = json.loads(requests[0].content)
    assert body["contents"][0]["parts"][0]["text"] == "user text"
    assert body["generationConfig"]["responseJsonSchema"] == {"type": "object"}


def test_key_is_sent_in_header_not_in_url():
    llm, requests = make_llm(httpx.Response(200, json=OK))
    ask(llm)
    assert requests[0].headers["x-goog-api-key"] == "secret-key"
    assert "secret-key" not in str(requests[0].url)


@pytest.mark.parametrize("failure", [httpx.Response(503), httpx.ReadTimeout("slow")])
def test_temporary_failure_is_retried(failure):
    llm, requests = make_llm(failure, httpx.Response(200, json=OK))
    assert ask(llm).text
    assert len(requests) == 2


def test_gives_up_after_two_retries():
    llm, requests = make_llm(*[httpx.Response(503) for _ in range(5)])
    with pytest.raises(LLMError, match="503"):
        ask(llm)
    assert len(requests) == 3  # 1 try + 2 retries


@pytest.mark.parametrize("status", [400, 403, 429])
def test_permanent_failure_is_not_retried(status):
    llm, requests = make_llm(httpx.Response(status))
    with pytest.raises(LLMError, match=str(status)):
        ask(llm)
    assert len(requests) == 1


def test_the_reason_is_shown_without_the_key():
    error = {"error": {"message": "API key secret-key is not valid"}}
    llm, _ = make_llm(httpx.Response(400, json=error))
    with pytest.raises(LLMError) as caught:
        ask(llm)
    assert "is not valid" in str(caught.value) and "secret-key" not in str(caught.value)


@pytest.mark.parametrize(
    "data",
    [
        {"promptFeedback": {"blockReason": "SAFETY"}},
        {"candidates": [{"finishReason": "MAX_TOKENS", "content": {"parts": [{"text": "{"}]}}]},
        {"candidates": [{"finishReason": "STOP", "content": {}}]},
    ],
    ids=["blocked", "cut-off", "empty"],
)
def test_unusable_answer_is_an_error(data):
    llm, _ = make_llm(httpx.Response(200, json=data))
    with pytest.raises(LLMError):
        ask(llm)


def test_missing_key_is_a_clear_error():
    with pytest.raises(LLMError, match="LLM_API_KEY"):
        GeminiLLM("", "test-model")
