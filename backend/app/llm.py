"""The LLM adapter: the only file that knows we use Gemini.

To switch provider, write another class with the same `generate_json` method
and return it from `get_llm()`. Nothing else in the app changes.

This file handles the connection (timeout, retries, errors). It does NOT judge
whether the answer is correct: that is the caller's job.
"""

from dataclasses import dataclass
from typing import Protocol

import httpx

from app.config import settings
from app.retry import DEFAULT_WAIT, with_retries

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


class LLMError(Exception):
    """Any LLM failure. The message is safe to show: it never contains the key."""


@dataclass
class LLMReply:
    text: str
    model: str
    tokens_in: int
    tokens_out: int


class LLM(Protocol):
    """What every provider must offer. Tests pass a fake one."""

    def generate_json(self, system: str, user: str, schema: dict) -> LLMReply: ...


class GeminiLLM:
    def __init__(
        self,
        api_key: str,
        model: str,
        transport: httpx.BaseTransport | None = None,  # tests replace the network here
        wait=DEFAULT_WAIT,  # tests skip the waiting
    ):
        if not api_key or not model:
            raise LLMError("LLM_API_KEY and LLM_MODEL must be set in .env")
        self.api_key = api_key
        self.model = model
        self.wait = wait
        self.client = httpx.Client(
            headers={"x-goog-api-key": api_key},  # a header, because URLs end up in logs
            timeout=settings.llm_timeout_seconds,
            transport=transport,
        )

    def generate_json(self, system: str, user: str, schema: dict) -> LLMReply:
        body = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": {
                "responseMimeType": "application/json",
                "responseJsonSchema": schema,
            },
        }
        return self._read(self._post(body))

    def _post(self, body: dict) -> dict:
        try:
            return with_retries(self._post_once, body, wait=self.wait)
        except httpx.TimeoutException as e:
            raise LLMError("The LLM did not answer in time") from e
        except httpx.HTTPStatusError as e:
            status = e.response.status_code
            if status == 429:
                raise LLMError("LLM quota reached (HTTP 429), try again later") from e
            raise LLMError(f"The LLM returned HTTP {status}{self._detail(e.response)}") from e
        except httpx.RequestError as e:
            raise LLMError("Could not connect to the LLM") from e
        except ValueError as e:  # the body was not JSON
            raise LLMError("The LLM returned an unreadable response") from e

    def _post_once(self, body: dict) -> dict:
        response = self.client.post(GEMINI_URL.format(model=self.model), json=body)
        response.raise_for_status()
        return response.json()

    def _detail(self, response: httpx.Response) -> str:
        """Google's own explanation, such as ": API key not valid", or nothing."""
        try:
            message = response.json()["error"]["message"]
        except (ValueError, KeyError, TypeError):
            return ""
        return ": " + str(message).replace(self.api_key, "***")[:200]  # hide the key, then shorten

    def _read(self, data: dict) -> LLMReply:
        candidates = data.get("candidates") or []
        if not candidates:  # e.g. the prompt was blocked
            reason = data.get("promptFeedback", {}).get("blockReason", "unknown")
            raise LLMError(f"The LLM gave no answer (reason: {reason})")

        # Anything but STOP means the answer is cut off or blocked.
        reason = candidates[0].get("finishReason")
        if reason != "STOP":
            raise LLMError(f"The LLM answer is incomplete (reason: {reason})")

        parts = candidates[0].get("content", {}).get("parts", [])
        text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
        if not text:
            raise LLMError("The LLM returned an empty answer")

        usage = data.get("usageMetadata", {})
        return LLMReply(
            text=text,
            model=self.model,
            tokens_in=usage.get("promptTokenCount", 0),
            # "Thinking" tokens are billed as output too.
            tokens_out=usage.get("candidatesTokenCount", 0) + usage.get("thoughtsTokenCount", 0),
        )


def get_llm() -> LLM:
    """Pick the provider named in .env."""
    if settings.llm_provider == "gemini":
        return GeminiLLM(settings.llm_api_key, settings.llm_model)
    raise LLMError(f"Unknown LLM_PROVIDER: {settings.llm_provider}")
