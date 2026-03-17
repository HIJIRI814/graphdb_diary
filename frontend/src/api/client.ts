import type { Entry, RelatedEntry, SemanticEntry } from "../types";

const BASE = "";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(BASE + path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`${res.status}: ${text}`);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

// ── Entries ──────────────────────────────────────────────────────────────────

export const listEntries = (): Promise<Entry[]> =>
  request("/entries/");

export const getEntry = (id: string): Promise<Entry> =>
  request(`/entries/${id}`);

export const createEntry = (body: Omit<Entry, "id" | "created_at">): Promise<Entry> =>
  request("/entries/", { method: "POST", body: JSON.stringify(body) });

export const updateEntry = (
  id: string,
  body: Partial<Omit<Entry, "id" | "created_at">>
): Promise<Entry> =>
  request(`/entries/${id}`, { method: "PUT", body: JSON.stringify(body) });

export const deleteEntry = (id: string): Promise<void> =>
  request(`/entries/${id}`, { method: "DELETE" });

export const getRelated = (id: string): Promise<RelatedEntry[]> =>
  request(`/entries/${id}/related`);

// ── Search ────────────────────────────────────────────────────────────────────

export interface SearchParams {
  q?: string;
  tags?: string[];
  from_date?: string;
  to_date?: string;
}

export const searchEntries = (params: SearchParams): Promise<Entry[]> => {
  const qs = new URLSearchParams();
  if (params.q) qs.set("q", params.q);
  if (params.tags) params.tags.forEach((t) => qs.append("tags", t));
  if (params.from_date) qs.set("from_date", params.from_date);
  if (params.to_date) qs.set("to_date", params.to_date);
  return request(`/search/?${qs.toString()}`);
};

export const listTags = (): Promise<string[]> => request("/search/tags");

// ── AI ────────────────────────────────────────────────────────────────────────

export const semanticSearch = (q: string, k = 5): Promise<SemanticEntry[]> =>
  request(`/ai/search?${new URLSearchParams({ q, k: String(k) })}`);
