"""All settings and safety limits live here, so they are easy to find and change.

Values come from environment variables (.env). The agent limits below are plain
constants on purpose: the brief asks for timeouts, bounded retries and a maximum
number of agent steps, and keeping them in one place makes them easy to show.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Read from ../.env (the repo root) or from real environment variables.
    model_config = SettingsConfigDict(env_file=("../.env", ".env"), extra="ignore")

    # LLM
    llm_provider: str = "gemini"
    llm_model: str = ""
    llm_api_key: str = ""

    # Live product source. Point it at a wrong address to see how a failed source is handled.
    live_api_url: str = "https://dummyjson.com/products"

    # App
    database_url: str = "sqlite:///./data/app.db"
    frontend_origin: str = "http://localhost:3000"
    # If set, every request must send it in the X-Access-Key header. Empty = open, for local use.
    access_key: str = ""

    # Agent safety limits
    max_agent_steps: int = 6          # stop the agent loop after this many steps
    max_agent_seconds: float = 60     # checked between steps, so one slow step can overrun it
    tool_timeout_seconds: float = 8   # per external API call
    llm_timeout_seconds: float = 30   # per LLM call
    max_retries: int = 2              # retries on timeout / 5xx only
    stale_after_days: int = 7         # a price older than this is flagged "stale"


# How compare_products ranks results. Each criterion scores 0 to 1; weights add up to 1.
RANK_WEIGHTS = {
    "price": 0.4,         # cheaper is better
    "match": 0.3,         # has the keywords and specs the user asked for
    "availability": 0.2,  # in stock is better
    "freshness": 0.1,     # the price was updated recently
}

# US dollars per 1 million tokens (input, output), paid tier, from the Gemini docs in
# November 2026: https://ai.google.dev/gemini-api/docs/pricing
# We use the free tier, so this only shows what a search WOULD cost.
LLM_PRICES = {"gemini-3.5-flash-lite": (0.30, 2.50)}

settings = Settings()
