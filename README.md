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

```bash
# 1. secrets
cp .env.example .env        # then fill in your keys

# 2. backend (http://localhost:8000, API docs at /docs)
cd backend
uv sync
uv run uvicorn app.main:app --reload

# 3. frontend (http://localhost:3000)
cd frontend
npm install
npm run dev
```

## Tests

```bash
cd backend && uv run pytest
```

## Docs

- `docs/architecture.md`: architecture, data sources and task plan.
