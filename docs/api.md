# API

Base URL: `http://localhost:8000`. Interactive docs, generated from the code: `/docs`.

If `ACCESS_KEY` is set in `.env`, send it in the `X-Access-Key` header, or you get a `401`. Only
`/api/health` works without it.

| Endpoint | What it does |
| --- | --- |
| `GET /api/health` | Says if the LLM key is set and if an access key is needed |
| `POST /api/search` | Runs the agent on one request |
| `GET /api/searches?q=&limit=50` | History, newest first. `q` filters by text, `limit` is 1 to 200 |
| `GET /api/searches/{id}` | One past search, exactly as it was shown |
| `GET /api/searches/{id}/export?format=json` | Download. `format` is `json` (everything) or `csv` (the comparison table) |

## Search

```bash
curl -X POST http://localhost:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "Laptop with 16 GB RAM under 1000 USD"}'
```

`query` is 2 to 500 characters. The answer, shortened:

```json
{
  "search_id": 7,
  "status": "done",
  "request": {"category": "laptop", "budget_max": 1000, "currency": "USD", "specs": {"ram_gb_min": 16}},
  "comparison": {
    "currency": "USD",
    "weights": {"price": 0.4, "match": 0.3, "availability": 0.2, "freshness": 0.1},
    "products": [
      {
        "rank": 1, "name": "Lumio WorkPad 15", "source": "seed",
        "price": 2733.88, "currency": "SAR", "price_converted": 729.03,
        "availability": "in_stock", "is_stale": false, "missing_fields": [],
        "url": "https://example.com/seed/souqtech/lum-workpad15",
        "score": 1.0, "score_parts": {"price": 1.0, "match": 1.0, "availability": 1.0, "freshness": 1.0}
      }
    ],
    "excluded": []
  },
  "recommendation": {
    "winner_rank": 1,
    "headline": "Best match: Lumio WorkPad 15, 729.03 USD",
    "claims": [{"text": "Lumio WorkPad 15 has 16 GB of RAM and costs 729.03 USD.", "cites": [1]}],
    "cautions": ["This is sample data, not a real shop offer."],
    "written_by": "llm"
  },
  "warnings": [],
  "trace": [{"step": 1, "tool": "search_live_api", "status": "ok", "summary": "5 products", "duration_ms": 412}],
  "tokens_in": 4200, "tokens_out": 360, "est_cost_usd": 0.00216
}
```

The numbers in `cites` are ranks in `comparison.products`.

| `status` | Meaning |
| --- | --- |
| `done` | The search finished. `products` can still be empty |
| `needs_clarification` | The request is not about a product |
| `failed` | Gemini or every source failed. `warnings` says why |

## Errors

| Code | When |
| --- | --- |
| 401 | The access key is missing or wrong |
| 404 | There is no saved search with this id |
| 422 | The input is not valid, such as an empty query |
| 503 | `LLM_API_KEY` or `LLM_MODEL` is not set |
