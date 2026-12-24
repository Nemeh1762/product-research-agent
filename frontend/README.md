# Dashboard

Next.js page for the product research agent. Setup is in the [main README](../README.md).

| File | What it does |
| --- | --- |
| `src/app/page.tsx` | Holds the state and calls the backend |
| `src/components/` | One file per panel: recommendation, comparison and filters, trace, history |
| `src/lib/api.ts` | The data types and the calls to the backend |
| `src/lib/strings.ts` | The dashboard's text in Arabic and English |
| `src/app/globals.css` | The colours and the base text size |

`npm run lint` checks the code and `npm run build` checks the types.
