# AI Product Research & Intelligent Search Agent

Project 01 of the Grids Apps AI & Automation training assignment.

The agent takes a shopping request in Arabic or English (category, budget, currency, specs),
searches a live product API (DummyJSON) plus a seeded catalog, and returns a ranked comparison with a
recommendation where every price and stock status comes from a cited source. It never invents
prices or availability.

## Stack

| Part      | Tech                                    | Folder      |
| --------- | --------------------------------------- | ----------- |
| Dashboard | Next.js + TypeScript + Tailwind         | `frontend/` |
| API/agent | Python + FastAPI + Pydantic             | `backend/`  |
| Storage   | SQLite via SQLModel                     | `backend/`  |
| LLM       | Google Gemini (free tier), behind one adapter so it can be swapped | `backend/` |

## Data sources

| Source | What it is | Key |
| --- | --- | --- |
| [DummyJSON](https://dummyjson.com/docs/products) | Live HTTP API with **sample** products | none |
| Seeded catalog | Our own fictional products, in USD, JOD and SAR | none |

Neither source has real shop prices. Every result is labelled with its source. Details and
limits are in `docs/architecture.md`.

## Run it locally

You need [uv](https://docs.astral.sh/uv/) and Node.js 20.9 or newer.

```bash
# 1. secrets (Windows PowerShell: copy .env.example .env)
cp .env.example .env        # then set LLM_API_KEY, a free key from https://aistudio.google.com

# 2. backend (http://localhost:8000, API docs at /docs)
cd backend
uv sync
uv run uvicorn app.main:app --reload

# 3. frontend, in a second terminal (http://localhost:3000)
cd frontend
npm install
npm run dev
```

## Tests and evaluation

```bash
cd backend
uv run pytest                                  # no network, no key
uv run python -m scripts.evaluate --offline    # 12 labelled queries, without AI
uv run python -m scripts.evaluate              # the same queries with Gemini and DummyJSON, about 7 minutes
uv run python -m scripts.demo_searches         # fills the history before a demo, about 5 minutes
```

The live run needs `LLM_API_KEY` and writes `docs/evaluation-live.md`.

## Where things are

| You want to change | Look in |
| --- | --- |
| Ranking weights, step and time limits, model prices | `backend/app/config.py` |
| What the agent may do next | `why_not()` in `backend/app/agent.py` |
| How the winner is chosen, and how the AI's text is checked | `backend/app/recommend.py` |
| The live product source | `backend/app/tools/search_live_api.py` |
| Sample data | `backend/data/seed_catalog.json`, made by `backend/scripts/make_seed_catalog.py` |

## Docs

- [Architecture](docs/architecture.md): diagram, data sources, safety rules and known limits
- [API](docs/api.md): every endpoint with an example
- [AI usage and cost](docs/ai-usage.md)
- [Offline evaluation](docs/evaluation-offline.md)
- [Demo script](docs/demo-script.md)
