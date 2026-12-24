# Demo script (about 4 minutes)

Before recording: run `uv run python -m scripts.demo_searches` in `backend` to fill the history, then start both servers. Leave about 30
seconds between searches because of the free tier's limit.

| Time | Do | Say |
| --- | --- | --- |
| 0:00 | Show the dashboard | It takes a request in Arabic or English, searches two sources, and recommends a product with its sources |
| 0:20 | Search `بدي لابتوب للدراسة، رام 16 جيجا على الأقل، تحت 1000 دولار` | Gemini only turned this into JSON. Show "what the agent understood" |
| 0:50 | Click `[1]` in the recommendation | Every claim points to a product. Show the score parts, the original price, the source link and the retrieval time |
| 1:20 | Scroll to the trace | Gemini chose each step, and code checked it. Show the tokens and the cost |
| 1:45 | Filter "in stock only", then download the CSV | The table can be filtered and exported |
| 2:05 | Search `بدي تابلت بحدود 900` | The budget has no currency, so it assumes dollars and says so |
| 2:35 | Search `Laptop with at least 64 GB RAM under 300 USD` | Nothing matches, so it recommends nothing |
| 3:00 | Set `LIVE_API_URL=https://dummyjson.com/broken` in `.env`, restart the backend, and repeat the first search | The live source fails. The trace shows the error and the catalog still answers |
| 3:35 | Open an old search from the history | It opens exactly as it was |
| 3:45 | Show `docs/evaluation-live.md` | 12 labelled queries, with the accuracy numbers |

Afterwards, remove the `LIVE_API_URL` line and restart the backend.
