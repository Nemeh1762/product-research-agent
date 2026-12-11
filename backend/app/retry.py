"""The one retry rule, used for every external call (the LLM and the product API)."""

import httpx
from tenacity import Retrying, retry_if_exception, stop_after_attempt, wait_exponential

from app.config import settings

DEFAULT_WAIT = wait_exponential(multiplier=0.5, max=4)  # 0.5s, then 1s


def is_temporary(error: BaseException) -> bool:
    """Retry only what may work a moment later: timeouts and server errors (5xx)."""
    if isinstance(error, httpx.HTTPStatusError):
        return error.response.status_code >= 500
    return isinstance(error, httpx.TimeoutException)


def with_retries(function, *args, wait=DEFAULT_WAIT):
    """Call function(*args). On a temporary failure, try again."""
    retrying = Retrying(
        stop=stop_after_attempt(1 + settings.max_retries),  # 1 try + the retries
        wait=wait,
        retry=retry_if_exception(is_temporary),
        reraise=True,  # after the last try, raise the real error
    )
    return retrying(function, *args)
