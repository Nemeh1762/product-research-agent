import type { Recommendation } from "@/lib/api";
import type { Strings } from "@/lib/strings";
import { Panel } from "./ui";

export function RecommendationPanel({ recommendation, language, t, onCite }: {
  recommendation: Recommendation;
  language: "ar" | "en"; // the language of the request, so also of this text
  t: Strings;
  onCite: (rank: number) => void; // the user clicked a [1]: show that product in the table
}) {
  // The text follows the request's language, not the dashboard's. dir="auto" would guess wrong
  // for an Arabic sentence that starts with an English product name.
  const dir = language === "ar" ? "rtl" : "ltr";

  return (
    <Panel title={t.recommendation}>
      <p dir={dir} className="text-xl font-semibold text-accent">{recommendation.headline}</p>

      <ul dir={dir} className="mt-3 space-y-2">
        {recommendation.claims.map((claim, i) => (
          <li key={i} className="max-w-[70ch] leading-relaxed">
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
        <div dir={dir} className="mt-4 rounded bg-warn-soft p-3 text-sm text-warn">
          <p dir="auto" className="font-semibold">{t.before}</p>
          <ul className="mt-1 list-disc space-y-0.5 ps-5">
            {recommendation.cautions.map((caution) => <li key={caution}>{caution}</li>)}
          </ul>
        </div>
      )}
      <p className="mt-3 text-sm text-muted">
        {recommendation.written_by === "llm" ? t.byLlm : t.byTemplate}
      </p>
    </Panel>
  );
}
