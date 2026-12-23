// Small building blocks that several parts of the dashboard share.

export function Panel({ title, side, children }: {
  title: string;
  side?: React.ReactNode; // shown at the end of the title line
  children: React.ReactNode;
}) {
  return (
    <section className="rounded-lg border border-line bg-surface p-4 sm:p-5">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-base font-semibold">{title}</h2>
        {side}
      </div>
      {children}
    </section>
  );
}

const TONES = {
  neutral: "bg-page text-muted",
  good: "bg-accent-soft text-accent",
  warn: "bg-warn-soft text-warn",
  bad: "bg-bad-soft text-bad",
};

export function Tag({ tone = "neutral", children }: {
  tone?: keyof typeof TONES;
  children: React.ReactNode;
}) {
  return (
    <span className={`inline-block rounded px-2 py-0.5 text-xs font-medium whitespace-nowrap ${TONES[tone]}`}>
      {children}
    </span>
  );
}

export function SmallButton(props: React.ComponentProps<"button">) {
  return (
    <button
      type="button"
      {...props}
      className="rounded border border-line bg-surface px-3 py-1.5 text-sm hover:border-accent hover:text-accent disabled:opacity-50"
    />
  );
}
