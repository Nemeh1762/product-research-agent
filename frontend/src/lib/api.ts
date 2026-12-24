// Everything the dashboard knows about the backend: the data types and the calls.
// The types mirror backend/app/schemas.py. If you change one, change the other.

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type SpecValue = string | number | boolean;

export type Offer = {
  source: string;
  source_id: string;
  name: string;
  price: number | null;
  currency: string | null;
  availability: string | null;
  url: string;
  retrieved_at: string;
  price_updated_at: string | null;
  specs: Record<string, SpecValue>;
  missing_fields: string[];
};

export type Product = Offer & {
  price_converted: number | null;
  is_stale: boolean;
  has_price_conflict: boolean;
  other_offers: Offer[];
  score: number;
  score_parts: Record<string, number>;
  rank: number;
};

export type Comparison = {
  currency: string;
  rates_date: string;
  weights: Record<string, number>;
  products: Product[];
  excluded: { product: Product; reason: string }[];
};

export type Recommendation = {
  winner_rank: number;
  headline: string;
  claims: { text: string; cites: number[] }[];
  cautions: string[];
  written_by: "llm" | "template";
};

export type TraceStep = {
  step: number;
  tool: string;
  status: string;
  reason: string;
  summary: string | null;
  error: string | null;
  duration_ms: number | null;
};

export type SearchRequest = {
  category: string;
  keywords: string[];
  budget_min: number | null;
  budget_max: number | null;
  currency: string | null;
  specs: Record<string, SpecValue>;
  language: "ar" | "en";
};

export type SearchStatus = "done" | "failed" | "needs_clarification";

export type SearchResult = {
  search_id: number;
  query: string;
  created_at: string;
  status: SearchStatus;
  request: SearchRequest | null;
  comparison: Comparison | null;
  recommendation: Recommendation | null;
  warnings: string[];
  trace: TraceStep[];
  latency_ms: number | null;
  model: string | null;
  prompt_version: string | null;
  tokens_in: number;
  tokens_out: number;
  est_cost_usd: number | null;
};

export type SearchSummary = {
  search_id: number;
  query: string;
  created_at: string;
  status: SearchStatus;
  headline: string | null;
  result_count: number;
};

export type Health = {
  llm_configured: boolean;
  access_key_required: boolean;
};

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number, // 0 = the backend could not be reached
  ) {
    super(message);
  }
}

// Kept in memory only, so closing the tab forgets it.
let accessKey = "";
export function setAccessKey(key: string) {
  accessKey = key;
}

async function call(path: string, options: RequestInit = {}): Promise<Response> {
  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      ...options,
      headers: { "Content-Type": "application/json", "X-Access-Key": accessKey },
    });
  } catch {
    throw new ApiError("The backend is not reachable. Is it running on port 8000?", 0);
  }
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const detail = typeof body?.detail === "string" ? body.detail : `HTTP ${response.status}`;
    throw new ApiError(detail, response.status);
  }
  return response;
}

export async function getHealth(): Promise<Health> {
  return (await call("/api/health")).json();
}

export async function runSearch(query: string): Promise<SearchResult> {
  return (await call("/api/search", { method: "POST", body: JSON.stringify({ query }) })).json();
}

export async function getHistory(): Promise<SearchSummary[]> {
  return (await call("/api/searches")).json();
}

export async function getSearch(id: number): Promise<SearchResult> {
  return (await call(`/api/searches/${id}`)).json();
}

export async function downloadExport(id: number, format: "json" | "csv") {
  // A plain link cannot send the access key, so fetch the file and then save it.
  const blob = await (await call(`/api/searches/${id}/export?format=${format}`)).blob();
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = `search-${id}.${format}`;
  link.click();
  URL.revokeObjectURL(link.href);
}
