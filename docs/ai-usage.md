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
estimate under the trace. In the live evaluation (`docs/evaluation-live.md`) a query took
1,927 tokens and 17.9 seconds on average, and all 12 queries would have cost $0.0138.

## What the live evaluation showed

- Gemini understood all 12 requests correctly. An earlier run read "inch" as a search word, which `intent-v3` fixed.
- 9 of 10 explanations passed our checks. For the other one the user saw the plain template instead.
- A person rated the 9 explanations 4.7 of 5 on average. One remark is about our design: when the budget
  has no currency, we assume US dollars and warn, but asking the user first may be better.
- Some explanations contained names from our data, such as `ram_gb`. Our code now replaces them with
  words. This was added after the run, so the report still shows them.

## Privacy

Google may use free-tier data, so do not enter personal or customer data.

## AI tools used to build this project

Claude Code wrote most of the code, tests and docs. Its commits have a `Co-Authored-By` line.
