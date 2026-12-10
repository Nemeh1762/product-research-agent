# Architecture and plan

The full plan (scope, stack, architecture diagram, data sources, data model, reliability rules
and task plan) is kept in the project plan document:
https://claude.ai/artifact/8tRJocRHm9BkTBzXJjRDMZ

## Request flow

1. Dashboard (Next.js) sends the user's text to `POST /api/search`.
2. Intent extraction: the LLM (Gemini) turns it into a validated `SearchRequest` JSON.
3. Agent loop: plans and calls tools, at most 6 steps.
4. Tools: live product API (Best Buy, eBay as backup), seeded catalog, compare.
5. Normalise, convert currency, dedupe, flag stale/missing data, rank.
6. Recommendation that cites only products the tools returned; everything saved to SQLite.

Prices, availability and URLs never come from the LLM, only from tool results.
