import type { SearchResult } from "@/lib/api";
import type { Strings } from "@/lib/strings";
import { Section, Status } from "./ui";

const TONE = { ok: "good", error: "bad", rejected: "warn" } as const;

export function TracePanel({ result, t }: { result: SearchResult; t: Strings }) {
  return (
    <Section
      title={t.trace}
      side={<span className="text-muted">{result.trace.length} {t.steps}, {((result.latency_ms ?? 0) / 1000).toFixed(1)} s</span>}
    >
      {/* The trace is technical and in English, so it always reads left to right. */}
      <ol dir="ltr" className="border-t-2 border-ink">
        {result.trace.map((s, i) => (
          <li key={i} className="grid grid-cols-[2rem_1fr] gap-2 border-b border-line pt-3.5 pb-2.5 lg:grid-cols-[2rem_20rem_1fr]">
            <span className="text-muted tabular-nums">{s.step}</span>
            <div className="flex flex-wrap items-baseline gap-x-3">
              <span className="font-semibold">{s.tool}</span>
              <Status tone={TONE[s.status as keyof typeof TONE] ?? "neutral"}>{s.status}</Status>
              {s.duration_ms !== null && <span className="text-muted tabular-nums">{s.duration_ms} ms</span>}
            </div>
            <div className="col-start-2 lg:col-start-3">
              {s.summary && <p>{s.summary}</p>}
              {s.error && <p className="text-bad">{s.error}</p>}
              {s.reason && <p className="text-muted">{s.reason}</p>}
            </div>
          </li>
        ))}
      </ol>
      <dl className="mt-4 grid gap-1 text-muted">
        <div>{t.usage}: <bdi>{result.model ?? t.unknown}, {result.tokens_in} in / {result.tokens_out} out, {result.prompt_version}</bdi></div>
        <div>{t.cost}: <bdi>{result.est_cost_usd === null ? t.unknown : `$${result.est_cost_usd.toFixed(5)}`}</bdi></div>
      </dl>
    </Section>
  );
}
