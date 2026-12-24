"""Runs the searches of the demo with Gemini, so the history is full before you show the app.

    uv run python -m scripts.demo_searches

Takes about 5 minutes. The searches appear in the app's history, and a copy of the answers
is written to data/demo_searches.json. In the last search the live source is broken on purpose.
"""

import json
import time

from sqlmodel import Session

from app.agent import run_agent
from app.config import settings
from app.db import engine, init_db
from app.llm import get_llm
from scripts.evaluate import BACKEND, RATE_LIMIT_RETRIES, hit_rate_limit

OUT = BACKEND / "data" / "demo_searches.json"
PAUSE = 30  # seconds, for the free tier's limit per minute

QUERIES = [
    "بدي لابتوب للدراسة، رام 16 جيجا على الأقل، تحت 1000 دولار",
    "Wireless over-ear headphones with noise cancelling, under 150 JOD",
    "بدي تابلت بحدود 900",
    "Laptop with at least 64 GB RAM under 300 USD",
    "بدي هدية حلوة",
]
BROKEN_SOURCE_QUERY = "Monitor with a refresh rate of at least 144 Hz, max 500 dollars"


def search(query: str, session: Session):
    """One search. If the free tier's limit was reached, wait a minute and try again."""
    for _ in range(RATE_LIMIT_RETRIES):
        result = run_agent(query, get_llm(), session)
        if not hit_rate_limit(result):
            return result
        print("   Free tier limit reached, waiting a minute...")
        time.sleep(60)
    return run_agent(query, get_llm(), session)


def main() -> None:
    init_db()
    queries = [*QUERIES, BROKEN_SOURCE_QUERY]
    answers = []
    with Session(engine) as session:
        for number, query in enumerate(queries, start=1):
            if number > 1:
                time.sleep(PAUSE)
            if query == BROKEN_SOURCE_QUERY:
                settings.live_api_url = "https://dummyjson.com/broken"
            result = search(query, session)
            print(f"{number}/{len(queries)}: {result.status}")
            if result.status == "failed":
                raise SystemExit("Stopped: " + " ".join(result.warnings))
            answers.append(result.model_dump(mode="json"))

    OUT.write_text(json.dumps(answers, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
