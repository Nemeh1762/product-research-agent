# Architecture and plan

The full plan (scope, stack, architecture diagram, data sources, data model, reliability rules
and task plan) is kept in the project plan document:
https://claude.ai/artifact/8tRJocRHm9BkTBzXJjRDMZ

## Request flow

```mermaid
flowchart TD
    U[Dashboard, Next.js] -->|POST /api/search| I[Intent extraction]
    I <-->|text to JSON| G[Gemini]
    I -->|validated SearchRequest| A{Agent loop, max 6 steps}
    A <-->|which tool next?| G
    A --> L[search_live_api] --> D[(DummyJSON)]
    A --> C[search_catalog] --> S[(Seed catalog)]
    A --> R[compare_products: convert, merge, budget, rank]
    R --> W[recommend: code picks the winner]
    W <-->|explain it| G
    W --> V[Code checks every claim]
    V --> DB[(SQLite)]
    DB --> U
    DB -->|history, JSON, CSV| U
```

1. Gemini turns the text into JSON. Pydantic validates it, with one repair attempt.
2. The agent asks Gemini for the next tool. `why_not()` rejects a step that makes no sense, such
   as finishing before both sources were tried. Each step is saved as a trace row.
3. `compare_products` converts prices, merges the same product from several stores, applies the
   budget and ranks. Weights: price 0.4, match 0.3, availability 0.2, freshness 0.1.
4. `recommend` picks the best-ranked product that has a price and is not out of stock. Gemini
   explains the choice, and code checks the explanation.
5. Everything is saved to SQLite, including the exact answer the user saw.

## Who decides what

| Decision | Made by |
| --- | --- |
| What the user asked for | Gemini, validated by code |
| Which tool runs next | Gemini, limited by code |
| Tool arguments, prices, stock, links, ranking, the winner, the cautions | Code only |
| The wording of the explanation | Gemini, checked by code. A template replaces it after two bad answers |

## How the explanation is checked

Gemini gets numbered facts and writes `{1}` where a product's name should go. It never sees names
or links, so text inside a product cannot give it instructions. A claim is rejected when it:

- names no product, or one that does not exist;
- has a number that is not in that product's facts or in the request;
- uses as a price a number that is not that product's price or the budget;
- uses another currency, mentions stock, or has a link.

**What this does not catch:** a false statement with no number in it, such as "{2} is lighter than
{1}" when it is not. That is why the live evaluation has a line for a person to rate each explanation.

## When something goes wrong

| Case | What happens |
| --- | --- |
| No match | No recommendation. The answer says how many products were outside the budget |
| A source fails | Up to 2 retries for timeouts and 5xx errors, then a warning. The other source is still used |
| Both sources fail | Status `failed`, no products |
| Budget without a currency | Dollars are assumed, with a warning |
| Request is not about a product | Status `needs_clarification` |
| Same product at different prices | The newest price is used. The others stay visible |
| Price older than 7 days | Marked as old, and it scores lower |
| Gemini fails while explaining | The template is used, and the trace says why |

## Security

- Keys are read from `.env`, which Git ignores. Logs have ids, status and timing only.
- `ACCESS_KEY` protects every endpoint except `/api/health`. It is empty by default, so set it before
  anyone else can reach the API. It is one shared key, not user accounts.
- CSV cells that start like an Excel formula are made harmless.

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

**Seed catalog dates:** the file stores each price's age in days, not a date. The dates are worked
out when the backend starts, so the catalog always has both fresh and old prices to show.
