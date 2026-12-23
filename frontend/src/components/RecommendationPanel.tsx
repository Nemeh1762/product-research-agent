import type { Recommendation } from "@/lib/api";
import type { Strings } from "@/lib/strings";
import { Panel } from "./ui";

export function RecommendationPanel({ recommendation, t, onCite }: {
  recommendation: Recommendation;
  t: Strings;
  onCite: (rank: number) => void; // the user clicked a [1]: show that product in the table
}) {
  return (
    <Panel title={t.recommendation}>
      {/* dir="auto" lets each text choose its own direction: an Arabic answer reads right to
          left even when the dashboard is in English. */}
      <p dir="auto" className="text-xl font-semibold text-accent">{recommendation.headline}</p>

      <ul className="mt-3 space-y-2">
        {recommendation.claims.map((claim, i) => (
          <li key={i} dir="auto" className="max-w-[70ch] leading-relaxed">
            {claim.text}{" "}
            {claim.cites.map((rank) => (
              <button
                key={rank}
                type="button"
                onClick={() => onCite(rank)}
                className="mx-0.5 rounded bg-accent-soft px-1.5 text-sm font-medium text-accent hover:underline"
              >
                [{rank}]
              </button>
            ))}
          </li>
        ))}
      </ul>

      {recommendation.cautions.length > 0 && (
        <div className="mt-4 rounded bg-warn-soft p-3 text-sm text-warn">
          <p className="font-semibold">{t.before}</p>
          <ul className="mt-1 list-disc space-y-0.5 ps-5">
            {recommendation.cautions.map((caution) => <li key={caution} dir="auto">{caution}</li>)}
          </ul>
        </div>
      )}
      <p className="mt-3 text-sm text-muted">
        {recommendation.written_by === "llm" ? t.byLlm : t.byTemplate}
      </p>
    </Panel>
  );
}
