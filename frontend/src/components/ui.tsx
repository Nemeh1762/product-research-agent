// Small building blocks that several parts of the dashboard share.

export function Section({ title, side, children }: {
  title: string;
  side?: React.ReactNode; // shown at the end of the title line
  children: React.ReactNode;
}) {
  return (
    <section>
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-2xl font-bold">{title}</h2>
        {side}
      </div>
      {children}
    </section>
  );
}

const TONES = {
  neutral: "text-muted",
  good: "text-accent",
  warn: "text-warn",
  bad: "text-bad",
};

/** A status in words. The color only helps; the text carries the meaning. */
export function Status({ tone = "neutral", children }: {
  tone?: keyof typeof TONES;
  children: React.ReactNode;
}) {
  return <span className={`font-semibold whitespace-nowrap ${TONES[tone]}`}>{children}</span>;
}
