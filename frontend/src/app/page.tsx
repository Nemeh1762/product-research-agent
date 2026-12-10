"use client";

// First page: checks that the dashboard can reach the FastAPI backend.
// The real search UI (results table, agent trace, history) comes in Phase 4.

import { useEffect, useState } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

type Health = {
  status: string;
  llm_configured: boolean;
  bestbuy_configured: boolean;
};

export default function Home() {
  const [health, setHealth] = useState<Health | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch(`${API_URL}/api/health`)
      .then((res) => res.json())
      .then(setHealth)
      .catch(() => setError("Backend is not reachable. Is uvicorn running on port 8000?"));
  }, []);

  return (
    <main className="mx-auto max-w-2xl p-8">
      <h1 className="text-2xl font-semibold">Product Research Agent</h1>
      <p className="mt-2 text-zinc-600">
        Search, compare and get a source-backed recommendation, in Arabic or English.
      </p>

      <section className="mt-8 rounded-lg border p-4">
        <h2 className="font-medium">System status</h2>
        {error && <p className="mt-2 text-red-600">{error}</p>}
        {!error && !health && <p className="mt-2">Checking…</p>}
        {health && (
          <ul className="mt-2 space-y-1">
            <li>Backend: {health.status}</li>
            <li>LLM key set: {health.llm_configured ? "yes" : "no"}</li>
            <li>Best Buy key set: {health.bestbuy_configured ? "yes" : "no"}</li>
          </ul>
        )}
      </section>
    </main>
  );
}
