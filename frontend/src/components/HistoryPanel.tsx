"use client";

import { useState } from "react";
import type { SearchSummary } from "@/lib/api";
import { moment, type Strings } from "@/lib/strings";
import { Panel } from "./ui";

export function HistoryPanel({ history, currentId, onOpen, t }: {
  history: SearchSummary[];
  currentId: number | undefined;
  onOpen: (id: number) => void;
  t: Strings;
}) {
  const [filter, setFilter] = useState("");
  const shown = history.filter((h) => h.query.toLowerCase().includes(filter.trim().toLowerCase()));

  return (
    <Panel title={t.history}>
      {history.length === 0 ? (
        <p className="text-sm text-muted">{t.historyEmpty}</p>
      ) : (
        <>
          <input
            dir="auto"
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            placeholder={t.historyFilter}
            aria-label={t.historyFilter}
            className="mb-2 w-full rounded border border-line bg-surface px-3 py-1.5 text-sm"
          />
          {shown.length === 0 && <p className="text-sm text-muted">{t.historyNoMatch}</p>}
          <ul className="max-h-[60vh] space-y-1 overflow-y-auto">
            {shown.map((h) => (
              <li key={h.search_id}>
                <button
                  type="button"
                  onClick={() => onOpen(h.search_id)}
                  aria-current={h.search_id === currentId}
                  className="w-full rounded px-2 py-2 text-start hover:bg-page aria-[current=true]:bg-accent-soft"
                >
                  <span dir="auto" className="line-clamp-2 text-sm">{h.query}</span>
                  <span className="mt-0.5 block text-xs text-muted">
                    <bdi>{moment(h.created_at)}</bdi>,{" "}
                    {h.status === "done" ? `${h.result_count} ${t.results}` : t.status[h.status]}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        </>
      )}
    </Panel>
  );
}
