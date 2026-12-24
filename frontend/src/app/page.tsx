"use client";

// The dashboard. This file holds the state and the calls to the backend.
// Each panel is its own file in src/components and only draws what it is given.

import { useCallback, useEffect, useState } from "react";
import { ComparisonPanel } from "@/components/ComparisonPanel";
import { HistoryPanel } from "@/components/HistoryPanel";
import { RecommendationPanel } from "@/components/RecommendationPanel";
import { TracePanel } from "@/components/TracePanel";
import { Section } from "@/components/ui";
import {
  ApiError, downloadExport, getHealth, getHistory, getSearch, runSearch, setAccessKey,
  type Health, type SearchRequest, type SearchResult, type SearchSummary,
} from "@/lib/api";
import { EXAMPLES, STRINGS, specLabel, type Lang, type Strings } from "@/lib/strings";

export default function Dashboard() {
  const [lang, setLang] = useState<Lang>("ar");
  const [page, setPage] = useState<"search" | "history">("search");
  const [query, setQuery] = useState("");
  const [result, setResult] = useState<SearchResult | null>(null);
  const [history, setHistory] = useState<SearchSummary[]>([]);
  const [health, setHealth] = useState<Health | null>(null);
  const [locked, setLocked] = useState(false); // the backend wants an access key
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [openRank, setOpenRank] = useState<number | null>(null);
  const t = STRINGS[lang];

  const showError = useCallback((e: unknown) => {
    if (e instanceof ApiError && e.status === 401) setLocked(true);
    setError(e instanceof Error ? e.message : String(e));
  }, []);

  // On first load: is the backend ready, and what was searched before?
  useEffect(() => {
    getHealth()
      .then((h) => {
        setHealth(h);
        if (h.access_key_required) setLocked(true);
        else return getHistory().then(setHistory);
      })
      .catch(showError);
  }, [showError]);

  /** Load one result, from a new search or from the history, and show it. */
  async function show(load: () => Promise<SearchResult>) {
    setBusy(true);
    setError(null);
    try {
      const loaded = await load();
      setResult(loaded);
      setQuery(loaded.query);
      setOpenRank(null);
      setPage("search");
      setHistory(await getHistory());
    } catch (e) {
      showError(e);
    } finally {
      setBusy(false);
    }
  }

  async function unlock(key: string) {
    setAccessKey(key);
    try {
      setHistory(await getHistory());
      setLocked(false);
      setError(null);
    } catch (e) {
      showError(e);
    }
  }

  function goToProduct(rank: number) {
    setOpenRank(rank);
    document.getElementById(`product-${rank}`)?.scrollIntoView({ behavior: "smooth", block: "center" });
  }

  return (
    <div dir={lang === "ar" ? "rtl" : "ltr"} lang={lang} className="lg:grid lg:grid-cols-[14rem_minmax(0,1fr)]">
      <header className="on-frame flex flex-wrap items-center gap-x-6 gap-y-2 bg-frame px-4 py-3 text-frame-ink lg:sticky lg:top-0 lg:h-dvh lg:flex-col lg:items-stretch lg:px-0 lg:py-7">
        <h1 className="text-2xl font-bold text-white lg:mb-6 lg:px-6">{t.title}</h1>
        <nav className="flex lg:flex-col">
          {(["search", "history"] as const).map((name) => (
            <button
              key={name}
              type="button"
              onClick={() => setPage(name)}
              aria-current={page === name ? "page" : undefined}
              className="cursor-pointer px-4 pt-2.5 pb-1.5 text-start text-lg hover:text-white aria-[current=page]:bg-panel aria-[current=page]:font-semibold aria-[current=page]:text-ink lg:px-6 lg:pt-3 lg:pb-2"
            >
              {t[name]}
            </button>
          ))}
        </nav>
        <button
          type="button"
          lang={lang === "ar" ? "en" : "ar"}
          onClick={() => setLang(lang === "ar" ? "en" : "ar")}
          className="ms-auto cursor-pointer underline underline-offset-4 hover:text-white lg:ms-0 lg:mt-auto lg:self-start lg:px-6"
        >
          {t.otherLang}
        </button>
      </header>

      <main className="min-w-0 max-w-[88rem] px-4 py-6 sm:px-10 sm:py-9" aria-busy={busy}>
        {locked && <AccessKeyForm t={t} onSubmit={unlock} />}
        {health && !health.llm_configured && <Message tone="bad">{t.noKey}</Message>}
        {error && <Message tone="bad">{error}</Message>}

        {page === "history" ? (
          <>
            <h2 className="mb-8 text-4xl font-bold">{t.history}</h2>
            <HistoryPanel history={history} t={t} onOpen={(id) => show(() => getSearch(id))} />
          </>
        ) : (
          <>
            <form
              className="mb-8"
              onSubmit={(e) => {
                e.preventDefault();
                show(() => runSearch(query));
              }}
            >
              {!result && <h2 className="mb-6 text-4xl font-bold">{t.ask}</h2>}
              <div className="flex flex-col gap-3 sm:flex-row">
                <input
                  // An empty box follows the dashboard's direction, a full one follows its own text.
                  dir={query ? "auto" : undefined}
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder={t.placeholder}
                  aria-label={t.ask}
                  minLength={2}
                  maxLength={500}
                  required
                  className="field min-w-0 flex-1 text-lg"
                />
                <button type="submit" disabled={busy} className="button-main">
                  {busy ? t.searching : t.search}
                </button>
              </div>
              {!result && !busy && (
                <div className="mt-8">
                  <p className="text-muted">{t.examples}</p>
                  <ul className="mt-2 space-y-2">
                    {EXAMPLES.map((example) => (
                      <li key={example}>
                        <button type="button" className="link text-start text-lg" onClick={() => setQuery(example)}>
                          <bdi>{example}</bdi>
                        </button>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </form>

            {busy && <p role="status" className="mb-6 text-lg text-muted">{t.searchingHint}</p>}
            {result && (
              <div className={`space-y-10 ${busy ? "opacity-50" : ""}`}>
                <ResultView
                  key={result.search_id} // a new search starts with fresh filters
                  result={result} t={t} openRank={openRank} setOpenRank={setOpenRank}
                  goToProduct={goToProduct} onError={showError}
                />
              </div>
            )}
          </>
        )}
      </main>
    </div>
  );
}

function ResultView({ result, t, openRank, setOpenRank, goToProduct, onError }: {
  result: SearchResult;
  t: Strings;
  openRank: number | null;
  setOpenRank: (rank: number | null) => void;
  goToProduct: (rank: number) => void;
  onError: (e: unknown) => void;
}) {
  const { comparison, recommendation, request, warnings } = result;
  const save = (format: "json" | "csv") => downloadExport(result.search_id, format).catch(onError);
  const exportButtons = (
    <div className="flex gap-2">
      <button type="button" className="button" onClick={() => save("csv")}>CSV</button>
      <button type="button" className="button" onClick={() => save("json")}>JSON</button>
    </div>
  );

  return (
    <>
      {result.status === "needs_clarification" && <Message tone="warn">{t.clarify}</Message>}
      {result.status === "failed" && <Message tone="bad">{t.failed}</Message>}
      {result.status === "done" && comparison?.products.length === 0 && <Message tone="warn">{t.noMatch}</Message>}

      {request && request.category !== "unknown" && <Understood request={request} t={t} />}
      {recommendation && (
        <RecommendationPanel recommendation={recommendation} language={request?.language ?? "en"} t={t} onCite={goToProduct} />
      )}
      {warnings.length > 0 && (
        <Section title={t.warnings}>
          {/* The backend writes these in English. */}
          <ul dir="ltr" className="list-disc space-y-1 ps-6 text-start">
            {warnings.map((w) => <li key={w}>{w}</li>)}
          </ul>
        </Section>
      )}
      {comparison && (
        <ComparisonPanel
          comparison={comparison} winnerRank={recommendation?.winner_rank}
          openRank={openRank} setOpenRank={setOpenRank} t={t} actions={exportButtons}
        />
      )}
      {result.trace.length > 0 && <TracePanel result={result} t={t} />}
    </>
  );
}

/** The validated request, so a misunderstanding is visible at once. */
function Understood({ request, t }: { request: SearchRequest; t: Strings }) {
  const { budget_min: min, budget_max: max } = request;
  let budget = t.noBudget;
  if (min !== null && max !== null) budget = `${min} – ${max}`;
  else if (max !== null) budget = `≤ ${max}`;
  else if (min !== null) budget = `≥ ${min}`;
  if (min !== null || max !== null) budget += ` ${request.currency ?? `(${t.noCurrency})`}`;

  const facts = [
    [t.anyCategory, request.category],
    [t.budget, budget],
    [t.specs, Object.entries(request.specs).map(([name, value]) => specLabel(name, value)).join(", ")],
    [t.keywords, request.keywords.join(", ")],
  ].filter(([, value]) => value);

  return (
    <section>
      <h2 className="mb-3 text-muted">{t.understood}</h2>
      <dl className="flex flex-wrap gap-x-12 gap-y-3 border-y-2 border-ink pt-4 pb-3">
        {facts.map(([name, value]) => (
          <div key={name}>
            <dt className="text-muted">{name}</dt>
            <dd className="text-xl font-semibold"><bdi>{value}</bdi></dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

function Message({ tone, children }: { tone: "warn" | "bad"; children: React.ReactNode }) {
  const colors = tone === "bad" ? "bg-bad-soft text-bad" : "bg-pick text-ink";
  return <p role="alert" dir="auto" className={`mb-6 px-5 pt-4 pb-3 text-lg ${colors}`}>{children}</p>;
}

function AccessKeyForm({ t, onSubmit }: { t: Strings; onSubmit: (key: string) => void }) {
  const [key, setKey] = useState("");
  return (
    <form
      className="mb-8 flex flex-wrap items-center gap-3"
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit(key);
      }}
    >
      <label className="flex items-center gap-3">
        {t.accessKey}
        <input type="password" value={key} onChange={(e) => setKey(e.target.value)} required
          className="field" />
      </label>
      <button type="submit" className="button">{t.accessKeySave}</button>
    </form>
  );
}
