import type { Recommendation } from "@/lib/api";
import type { Strings } from "@/lib/strings";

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
    <section className="bg-pick px-5 py-6 sm:px-8">
      <h2 className="font-semibold">{t.recommendation}</h2>
      <p dir={dir} className="mt-1 text-3xl leading-snug font-bold">{recommendation.headline}</p>

      <ul dir={dir} className="mt-4 space-y-2 text-lg">
        {recommendation.claims.map((claim, i) => (
          <li key={i} className="max-w-[70ch] leading-relaxed">
            {claim.text}{" "}
            {claim.cites.map((rank) => (
              <button
                key={rank}
                type="button"
                onClick={() => onCite(rank)}
                className="link mx-1 font-semibold"
              >
                [{rank}]
              </button>
            ))}
          </li>
        ))}
      </ul>

      {recommendation.cautions.length > 0 && (
        <div dir={dir} className="mt-5">
          <p dir="auto" className="font-semibold">{t.before}</p>
          <ul className="mt-1 list-disc space-y-0.5 ps-5">
            {recommendation.cautions.map((caution) => <li key={caution}>{caution}</li>)}
          </ul>
        </div>
      )}
      <p className="mt-5">
        {recommendation.written_by === "llm" ? t.byLlm : t.byTemplate}
      </p>
    </section>
  );
}
