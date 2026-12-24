"""Runs the 12 labelled queries in data/eval_queries.json and writes a report to docs/.

    uv run python -m scripts.evaluate             the real test: Gemini + DummyJSON + catalog
    uv run python -m scripts.evaluate --offline   no network: tests only our own code

What is measured:
- Intent:         how many of the 5 fields (category, budgets, currency, specs) are right.
- Precision:      of the catalog products we returned, how many are relevant.
- Recall:         of the relevant catalog products, how many we returned.
- Recommendation: is the chosen product relevant (or nothing chosen, if nothing is)?

The relevant products were chosen by hand from the seed catalog, by model number. Live
products have no labels, so precision and recall look at the catalog only.
"""

import argparse
import json
import time
from datetime import date
from pathlib import Path

from sqlmodel import Session, SQLModel, create_engine

from app.agent import PROMPT_VERSIONS, run_agent
from app.db import load_seed_catalog
from app.llm import LLMError, LLMReply, get_llm
from app.schemas import SearchRequest, SearchResponse
from app.tools.search_live_api import SourceUnavailable

BACKEND = Path(__file__).parent.parent
QUERIES = BACKEND / "data" / "eval_queries.json"
DOCS = BACKEND.parent / "docs"
FIELDS = ["category", "budget_min", "budget_max", "currency", "specs"]


RATE_LIMIT_RETRIES = 2


class OfflineLLM:
    """Stands in for Gemini with --offline: gives the labelled request and a fixed plan.

    So an offline run says nothing about how well Gemini understands people.
    """

    def __init__(self, case: dict):
        plan = ["search_live_api", "search_catalog", "compare_products", "finish"]
        self.answers = [case["expected"] | {"language": case["lang"]}, *({"tool": tool} for tool in plan)]

    def generate_json(self, system, user, schema) -> LLMReply:
        if not self.answers:  # the explanation: use the template
            raise LLMError("Offline run")
        return LLMReply(json.dumps(self.answers.pop(0)), "offline", 0, 0)


def offline_source(args):
    raise SourceUnavailable("Offline run")


def hit_rate_limit(result: SearchResponse) -> bool:
    """The free tier's limit per minute says nothing about quality, so such a query is run again."""
    return "HTTP 429" in " ".join([*result.warnings, *(step.error or "" for step in result.trace)])


# --- Measuring one query ---


def measure(case: dict, result: SearchResponse) -> dict:
    relevant = set(case["relevant"])
    products = result.comparison.products if result.comparison else []
    returned = {p.model_number for p in products if p.source == "seed"}
    hits = len(relevant & returned)
    return {
        "id": case["id"], "lang": case["lang"], "query": case["query"], "note": case.get("note", ""),
        "status": result.status,
        "status_ok": result.status == case.get("status", "done"),
        "wrong_fields": wrong_fields(case["expected"], result.request),
        "understood": result.request.model_dump_json(exclude_defaults=True) if result.request else "nothing",
        # With nothing to find, returning nothing is a perfect score.
        "precision": hits / len(returned) if returned else float(not relevant),
        "recall": hits / len(relevant) if relevant else 1.0,
        "recommendation_ok": recommendation_ok(relevant, result),
        "headline": result.recommendation.headline if result.recommendation else "none",
        "claims": [claim.text for claim in result.recommendation.claims] if result.recommendation else [],
        "cautions": result.recommendation.cautions if result.recommendation else [],
        "written_by": result.recommendation.written_by if result.recommendation else "-",
        "warnings": result.warnings,
        "seconds": (result.latency_ms or 0) / 1000,
        "tokens": result.tokens_in + result.tokens_out,
        "cost": result.est_cost_usd or 0,
    }


def wrong_fields(expected: dict, actual: SearchRequest | None) -> list[str]:
    if actual is None:
        return FIELDS
    if expected["category"] == "unknown":  # then the other fields do not matter
        return [] if actual.category == "unknown" else ["category"]
    wanted = SearchRequest(**expected)
    return [name for name in FIELDS if getattr(wanted, name) != getattr(actual, name)]


def recommendation_ok(relevant: set[str], result: SearchResponse) -> bool:
    if result.recommendation is None:
        return not relevant
    winner = next(p for p in result.comparison.products if p.rank == result.recommendation.winner_rank)
    if winner.source == "seed":
        return winner.model_number in relevant
    # A live product has no label. It counts only if every wanted spec was confirmed.
    return not any(field.startswith("specs.") for field in winner.missing_fields)


# --- The report ---


def report(rows: list[dict], offline: bool) -> str:
    def average(name):
        return f"{sum(row[name] for row in rows) / len(rows):.0%}"

    intent = 1 - sum(len(row["wrong_fields"]) for row in rows) / (len(rows) * len(FIELDS))
    lines = [
        f"# Evaluation ({'offline' if offline else 'live'} run)",
        "",
        f"{date.today()}, {len(rows)} queries ({sum(r['lang'] == 'ar' for r in rows)} Arabic, "
        f"{sum(r['lang'] == 'en' for r in rows)} English), prompts `{PROMPT_VERSIONS}`.",
        "How each number is measured is explained at the top of `backend/scripts/evaluate.py`.",
        "",
    ]
    if offline:
        lines += [
            "**No AI model was used in this run.** The labelled request was given to the agent directly, "
            "and only the seed catalog was searched. It tests filtering, budget, ranking and the choice "
            "of the winner. It does not test how well Gemini understands or explains.",
            "",
        ]
    lines += ["| Measure | Result |", "| --- | --- |"]
    if not offline:
        lines.append(f"| Intent fields correct | {intent:.0%} |")
    lines += [
        f"| Expected status | {average('status_ok')} |",
        f"| Retrieval precision | {average('precision')} |",
        f"| Retrieval recall | {average('recall')} |",
        f"| Recommendation relevant | {average('recommendation_ok')} |",
    ]
    if not offline:
        lines += [
            f"| Explanations written by the LLM | {sum(r['written_by'] == 'llm' for r in rows)} "
            f"of {sum(r['written_by'] != '-' for r in rows)} |",
            f"| Average time | {sum(r['seconds'] for r in rows) / len(rows):.1f} s |",
            f"| Average tokens | {sum(r['tokens'] for r in rows) / len(rows):.0f} |",
            f"| Estimated cost of all queries, on the paid tier | ${sum(r['cost'] for r in rows):.4f} |",
        ]
    lines += [
        "",
        "## Each query",
        "",
        "| # | Query | Wrong fields | Status | Precision | Recall | Relevant | Recommendation |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        lines.append(
            f"| {r['id']} | {r['query']} | {'not tested' if offline else ', '.join(r['wrong_fields']) or 'none'} | {r['status']} "
            f"| {r['precision']:.0%} | {r['recall']:.0%} | {'yes' if r['recommendation_ok'] else '**no**'} "
            f"| {r['headline']} |"
        )
    lines += ["", "## What the user saw", ""]
    for r in rows:
        lines.append(f"**{r['id']}. {r['query']}**" + (f" ({r['note']})" if r["note"] else ""))
        lines.append("")
        if r["wrong_fields"] and not offline:
            lines.append(f"- Gemini understood: `{r['understood']}`")
        lines += [f"- {text}" for text in [
            *r["claims"],
            *(f"Caution: {c}" for c in r["cautions"]),
            *(f"Warning: {w}" for w in r["warnings"]),
        ]] or ["- nothing"]
        if r["written_by"] == "llm":
            lines.append("- Explanation quality, 1 to 5, rated by a person: ___")
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate the agent on the labelled queries.")
    parser.add_argument("--offline", action="store_true", help="no Gemini and no DummyJSON")
    parser.add_argument("--pause", type=float, default=30,
                        help="seconds between queries, for the free tier's limit per minute")
    args = parser.parse_args()

    # A temporary database, so the test does not fill your search history.
    engine = create_engine("sqlite://")
    SQLModel.metadata.create_all(engine)
    cases = json.loads(QUERIES.read_text(encoding="utf-8"))
    rows = []
    with Session(engine) as session:
        load_seed_catalog(session)
        for case in cases:
            if rows and not args.offline:
                time.sleep(args.pause)
            llm = OfflineLLM(case) if args.offline else get_llm()
            live_search = offline_source if args.offline else None
            result = run_agent(case["query"], llm, session, live_search=live_search)
            for _ in range(RATE_LIMIT_RETRIES):
                if not hit_rate_limit(result):
                    break
                print(f"{case['id']}/{len(cases)}: free tier limit reached, waiting a minute...")
                time.sleep(60)
                result = run_agent(case["query"], llm, session, live_search=live_search)
            rows.append(measure(case, result))
            print(f"{case['id']}/{len(cases)}: {result.status}, {rows[-1]['headline']}")
            if result.status == "failed":
                print("   Why:", " ".join(result.warnings))
                if len(rows) == 1:  # a wrong key or model fails every query, so do not wait for all
                    raise SystemExit("Stopped: the first query failed. Fix the reason above, then run again.")

    out = DOCS / f"evaluation-{'offline' if args.offline else 'live'}.md"
    out.write_text(report(rows, args.offline), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
