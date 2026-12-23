import type { SearchResult } from "@/lib/api";
import type { Strings } from "@/lib/strings";
import { Panel, Tag } from "./ui";

const TONE = { ok: "good", error: "bad", rejected: "warn" } as const;

export function TracePanel({ result, t }: { result: SearchResult; t: Strings }) {
  return (
    <Panel
      title={t.trace}
      side={<span className="text-sm text-muted">{result.trace.length} {t.steps}, {((result.latency_ms ?? 0) / 1000).toFixed(1)} s</span>}
    >
      {/* The trace is technical and in English, so it always reads left to right. */}
      <ol dir="ltr" className="space-y-3">
        {result.trace.map((s, i) => (
          <li key={i} className="grid grid-cols-[1.5rem_1fr] gap-2 text-sm">
            <span className="text-muted tabular-nums">{s.step}</span>
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <code className="font-medium">{s.tool}</code>
                <Tag tone={TONE[s.status as keyof typeof TONE] ?? "neutral"}>{s.status}</Tag>
                {s.duration_ms !== null && <span className="text-muted tabular-nums">{s.duration_ms} ms</span>}
              </div>
              {s.summary && <p className="mt-1">{s.summary}</p>}
              {s.error && <p className="mt-1 text-bad">{s.error}</p>}
              {s.reason && <p className="mt-1 text-muted">{s.reason}</p>}
            </div>
          </li>
        ))}
      </ol>
      <dl className="mt-4 grid gap-1 border-t border-line pt-3 text-sm text-muted">
        <div>{t.usage}: <bdi>{result.model ?? t.unknown}, {result.tokens_in} in / {result.tokens_out} out, {result.prompt_version}</bdi></div>
        <div>{t.cost}: <bdi>{result.est_cost_usd === null ? t.unknown : `$${result.est_cost_usd.toFixed(5)}`}</bdi></div>
      </dl>
    </Panel>
  );
}
