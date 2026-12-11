# Architecture and plan

The full plan (scope, stack, architecture diagram, data sources, data model, reliability rules
and task plan) is kept in the project plan document:
https://claude.ai/artifact/8tRJocRHm9BkTBzXJjRDMZ

## Request flow

1. Dashboard (Next.js) sends the user's text to `POST /api/search`.
2. Intent extraction: the LLM (Gemini) turns it into a validated `SearchRequest` JSON.
3. Agent loop: plans and calls tools, at most 6 steps.
4. Tools: live product API (DummyJSON), seeded catalog, compare.
5. Normalise, convert currency, dedupe, flag stale/missing data, rank.
6. Recommendation that cites only products the tools returned; everything saved to SQLite.

Prices, availability and URLs never come from the LLM, only from tool results.

## Data sources

This replaces the "Data sources" section of the plan document.

| Source | Role | Label in results |
| --- | --- | --- |
| DummyJSON (`https://dummyjson.com/products/search?q=...`) | Live source, no key | `dummyjson` |
| `backend/data/seed_catalog.json` | Second source, works offline | `seed` |

**Why not Best Buy or eBay:** both need a phone number to be verified before giving out a key.

**Known limits of DummyJSON:**

- Its products are sample data, not real shop prices.
- It states no currency. We assume USD and list `currency` in `missing_fields`.
- It gives no specs (RAM, storage...), so wanted specs are listed as missing.
- Its "last updated" dates are old, so most prices are flagged stale.
- It has no monitors, and few headphones or tablets.

**To use another shop later:** change only `backend/app/tools/search_live_api.py`. It must return
`FoundProduct` items and raise `SourceUnavailable` when the source fails.
