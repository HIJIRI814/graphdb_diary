import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { listEntries, searchEntries, listTags, semanticSearch } from "../api/client";
import type { Entry, SemanticEntry } from "../types";
import EntryCard from "../components/EntryCard";
import SearchBar from "../components/SearchBar";

type Mode = "keyword" | "semantic";

export default function Home() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [entries, setEntries] = useState<Entry[]>([]);
  const [scores, setScores] = useState<Record<string, number>>({});
  const [allTags, setAllTags] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);
  const [searching, setSearching] = useState(false);

  // URL が検索状態の単一ソース
  const mode = (searchParams.get("mode") ?? "keyword") as Mode;
  const q = searchParams.get("q") ?? "";
  const selectedTags = searchParams.getAll("tag");
  const fromDate = searchParams.get("from") ?? "";
  const toDate = searchParams.get("to") ?? "";
  const aiQ = searchParams.get("ai") ?? "";

  const isFiltered =
    mode === "semantic" ? !!aiQ : !!(q || selectedTags.length || fromDate || toDate);

  useEffect(() => {
    listTags().then((t) => {
      setAllTags(t);
      setLoading(false);
    });
  }, []);

  // URL が変わるたびに検索を実行（ブラウザ「戻る」含む）
  useEffect(() => {
    setScores({});
    if (mode === "semantic" && aiQ) {
      setSearching(true);
      semanticSearch(aiQ)
        .then((results: SemanticEntry[]) => {
          setEntries(results);
          setScores(Object.fromEntries(results.map((r) => [r.id, r.score])));
        })
        .finally(() => setSearching(false));
    } else {
      const empty = !q && !selectedTags.length && !fromDate && !toDate;
      if (empty) {
        listEntries().then(setEntries);
      } else {
        searchEntries({
          q: q || undefined,
          tags: selectedTags.length ? selectedTags : undefined,
          from_date: fromDate || undefined,
          to_date: toDate || undefined,
        }).then(setEntries);
      }
    }
  }, [searchParams]);

  // SearchBar のコールバック群（URL を更新するだけ）
  const handleSearch = (p: {
    q?: string;
    tags?: string[];
    fromDate?: string;
    toDate?: string;
  }) => {
    const next = new URLSearchParams();
    if (p.q) next.set("q", p.q);
    p.tags?.forEach((t) => next.append("tag", t));
    if (p.fromDate) next.set("from", p.fromDate);
    if (p.toDate) next.set("to", p.toDate);
    setSearchParams(next, { replace: true });
  };

  const handleSemanticSearch = (query: string) => {
    setSearchParams({ mode: "semantic", ai: query }, { replace: true });
  };

  const handleModeChange = (next: Mode) => {
    setSearchParams(next === "keyword" ? {} : { mode: "semantic" }, { replace: true });
  };

  const handleReset = () => {
    setSearchParams({}, { replace: true });
  };

  if (loading) {
    return <div className="text-center text-stone-400 py-20">読み込み中...</div>;
  }

  return (
    <div>
      <SearchBar
        allTags={allTags}
        mode={mode}
        q={q}
        selectedTags={selectedTags}
        fromDate={fromDate}
        toDate={toDate}
        aiQ={aiQ}
        onModeChange={handleModeChange}
        onSearch={handleSearch}
        onSemanticSearch={handleSemanticSearch}
        onReset={handleReset}
      />

      {searching && (
        <div className="text-center text-stone-400 py-10 text-sm">AI検索中...</div>
      )}

      {!searching && entries.length === 0 ? (
        <div className="text-center text-stone-400 py-20">
          {isFiltered
            ? "該当する日記が見つかりませんでした"
            : "まだ日記がありません。最初の一言を書いてみましょう！"}
        </div>
      ) : (
        !searching && (
          <>
            <p className="text-xs text-stone-400 mb-3">
              {isFiltered ? `検索結果: ${entries.length}件` : `${entries.length}件の日記`}
            </p>
            <div className="space-y-4">
              {entries.map((entry) => (
                <EntryCard key={entry.id} entry={entry} score={scores[entry.id]} />
              ))}
            </div>
          </>
        )
      )}
    </div>
  );
}
