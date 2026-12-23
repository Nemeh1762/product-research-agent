"use client";

// The dashboard. This file holds the state and the calls to the backend.
// Each panel is its own file in src/components and only draws what it is given.

import { useCallback, useEffect, useState } from "react";
import { ComparisonPanel } from "@/components/ComparisonPanel";
import { HistoryPanel } from "@/components/HistoryPanel";
import { RecommendationPanel } from "@/components/RecommendationPanel";
import { TracePanel } from "@/components/TracePanel";
import { Panel, SmallButton, Tag } from "@/components/ui";
import {
  ApiError, downloadExport, getHealth, getHistory, getSearch, runSearch, setAccessKey,
  type Health, type SearchRequest, type SearchResult, type SearchSummary,
} from "@/lib/api";
import { EXAMPLES, STRINGS, specLabel, type Lang, type Strings } from "@/lib/strings";

export default function Dashboard() {
  const [lang, setLang] = useState<Lang>("ar");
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
    <div dir={lang === "ar" ? "rtl" : "ltr"} lang={lang} className="mx-auto max-w-7xl p-4 sm:p-6">
      <header className="mb-5 flex items-center justify-between gap-4">
        <h1 className="text-2xl font-semibold">{t.title}</h1>
        <SmallButton lang={lang === "ar" ? "en" : "ar"} onClick={() => setLang(lang === "ar" ? "en" : "ar")}>
          {t.otherLang}
        </SmallButton>
      </header>

      {locked && <AccessKeyForm t={t} onSubmit={unlock} />}
      {health && !health.llm_configured && <Message tone="bad">{t.noKey}</Message>}
      {error && <Message tone="bad">{error}</Message>}

      <form
        className="mb-5"
        onSubmit={(e) => {
          e.preventDefault();
          show(() => runSearch(query));
        }}
      >
        <div className="flex flex-col gap-2 sm:flex-row">
          <input
            // An empty box follows the dashboard's direction, a full one follows its own text.
            dir={query ? "auto" : undefined}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={t.placeholder}
            aria-label={t.placeholder}
            minLength={2}
            maxLength={500}
            required
            className="min-w-0 flex-1 rounded-lg border border-line bg-surface px-4 py-3 placeholder:text-muted"
          />
          <button
            type="submit"
            disabled={busy}
            className="rounded-lg bg-accent px-7 py-3 font-semibold text-on-accent hover:opacity-90 disabled:opacity-60"
          >
            {busy ? t.searching : t.search}
          </button>
        </div>
        {!result && (
          <div className="mt-3 flex flex-wrap items-center gap-2 text-sm">
            <span className="text-muted">{t.examples}:</span>
            {EXAMPLES.map((example) => (
              <SmallButton key={example} dir="auto" onClick={() => setQuery(example)}>{example}</SmallButton>
            ))}
          </div>
        )}
      </form>

      <div className="grid grid-cols-[minmax(0,1fr)] items-start gap-5 lg:grid-cols-[17rem_minmax(0,1fr)]">
        <aside className="order-last lg:order-first">
          <HistoryPanel history={history} currentId={result?.search_id} t={t}
            onOpen={(id) => show(() => getSearch(id))} />
        </aside>

        <main className="grid grid-cols-[minmax(0,1fr)] gap-5" aria-busy={busy}>
          {busy && <p role="status" className="text-muted">{t.searchingHint}</p>}
          {result && (
            <div className={`grid grid-cols-[minmax(0,1fr)] gap-5 ${busy ? "opacity-50" : ""}`}>
              <ResultView
                key={result.search_id} // a new search starts with fresh filters
                result={result} t={t} openRank={openRank} setOpenRank={setOpenRank}
                goToProduct={goToProduct} onError={showError}
              />
            </div>
          )}
        </main>
      </div>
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
      <SmallButton onClick={() => save("csv")}>CSV</SmallButton>
      <SmallButton onClick={() => save("json")}>JSON</SmallButton>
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
        <Panel title={t.warnings}>
          {/* The backend writes these in English. */}
          <ul dir="ltr" className="list-disc space-y-1 ps-5 text-sm">
            {warnings.map((w) => <li key={w}>{w}</li>)}
          </ul>
        </Panel>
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

  return (
    <div className="flex flex-wrap items-center gap-2 text-sm">
      <span className="text-muted">{t.understood}:</span>
      <Tag tone="good">{t.anyCategory}: <bdi>{request.category}</bdi></Tag>
      <Tag tone="good">{t.budget}: <bdi>{budget}</bdi></Tag>
      {Object.entries(request.specs).map(([name, value]) => (
        <Tag key={name} tone="good"><bdi>{specLabel(name, value)}</bdi></Tag>
      ))}
      {request.keywords.map((word) => <Tag key={word}><bdi>{word}</bdi></Tag>)}
    </div>
  );
}

function Message({ tone, children }: { tone: "warn" | "bad"; children: React.ReactNode }) {
  const colors = tone === "bad" ? "bg-bad-soft text-bad" : "bg-warn-soft text-warn";
  return <p role="alert" dir="auto" className={`mb-4 rounded-lg px-4 py-3 ${colors}`}>{children}</p>;
}

function AccessKeyForm({ t, onSubmit }: { t: Strings; onSubmit: (key: string) => void }) {
  const [key, setKey] = useState("");
  return (
    <form
      className="mb-4 flex flex-wrap items-center gap-2"
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit(key);
      }}
    >
      <label className="flex items-center gap-2 text-sm">
        {t.accessKey}
        <input type="password" value={key} onChange={(e) => setKey(e.target.value)} required
          className="rounded border border-line bg-surface px-3 py-1.5" />
      </label>
      <SmallButton type="submit">{t.accessKeySave}</SmallButton>
    </form>
  );
}
