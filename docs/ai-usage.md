# AI usage and cost

**Model:** Google Gemini, `gemini-3.5-flash-lite`, on the free tier. It is behind one adapter,
`backend/app/llm.py`, so another provider needs a change in that file only.

## Calls per search

| Call | How many | Prompt version |
| --- | --- | --- |
| Understand the request | 1, or 2 with a repair | `intent-v3` |
| Choose the next tool | usually 4, at most 6 | `agent-v2` |
| Explain the recommendation | 1, or 2 with a repair. None when nothing matched | `explain-v2` |

A usual search is 6 calls. The code allows at most 10, before network retries. The free tier limits
calls per minute, so several searches in a row can reach the limit (HTTP 429). The answer then says so.

## Cost

We pay nothing. Every search saves its tokens and what they would cost on the paid tier, $0.30 per
1 million input tokens and $2.50 per 1 million output tokens
([Google's page](https://ai.google.dev/gemini-api/docs/generate-content/whats-new-gemini-3.6), read in
December 2026). The prices are in `LLM_PRICES` in `backend/app/config.py`. The dashboard shows the
estimate under the trace. Measured averages are in `docs/evaluation-live.md` after the live evaluation.

## Privacy

Google may use free-tier data, so do not enter personal or customer data.

## AI tools used to build this project

Claude Code wrote much of the code, tests and docs. Its commits have a `Co-Authored-By` line.
