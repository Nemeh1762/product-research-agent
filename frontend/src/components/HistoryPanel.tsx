"use client";

import { useState } from "react";
import type { SearchSummary } from "@/lib/api";
import { moment, type Strings } from "@/lib/strings";
import { Status } from "./ui";

export function HistoryPanel({ history, onOpen, t }: {
  history: SearchSummary[];
  onOpen: (id: number) => void;
  t: Strings;
}) {
  const [filter, setFilter] = useState("");
  const shown = history.filter((h) => h.query.toLowerCase().includes(filter.trim().toLowerCase()));

  if (history.length === 0) return <p className="text-lg text-muted">{t.historyEmpty}</p>;
  return (
    <>
      <input
        dir={filter ? "auto" : undefined}
        value={filter}
        onChange={(e) => setFilter(e.target.value)}
        placeholder={t.historyFilter}
        aria-label={t.historyFilter}
        className="field mb-6 w-full max-w-md"
      />
      {shown.length === 0 && <p className="text-lg text-muted">{t.historyNoMatch}</p>}
      <ul className="border-t-2 border-ink">
        {shown.map((h) => (
          <li key={h.search_id} className="grid gap-x-8 border-b border-line pt-4 pb-3 md:grid-cols-[minmax(0,1fr)_minmax(0,1fr)_9rem]">
            <button type="button" onClick={() => onOpen(h.search_id)} className="link text-start text-lg">
              <bdi>{h.query}</bdi>
            </button>
            <span>
              {h.status !== "done" ? (
                <Status tone={h.status === "failed" ? "bad" : "warn"}>{t.status[h.status]}</Status>
              ) : (
                <bdi>{h.headline ?? t.noResults}</bdi>
              )}
            </span>
            <span className="text-muted"><bdi>{moment(h.created_at)}</bdi></span>
          </li>
        ))}
      </ul>
    </>
  );
}
