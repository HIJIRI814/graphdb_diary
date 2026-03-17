import { useEffect, useState } from "react";

type Mode = "keyword" | "semantic";

interface Props {
  allTags: string[];
  mode: Mode;
  q: string;
  selectedTags: string[];
  fromDate: string;
  toDate: string;
  aiQ: string;
  onModeChange: (mode: Mode) => void;
  onSearch: (p: { q?: string; tags?: string[]; fromDate?: string; toDate?: string }) => void;
  onSemanticSearch: (q: string) => void;
  onReset: () => void;
}

export default function SearchBar({
  allTags,
  mode,
  q,
  selectedTags,
  fromDate,
  toDate,
  aiQ,
  onModeChange,
  onSearch,
  onSemanticSearch,
  onReset,
}: Props) {
  // テキスト入力はローカルに下書き管理（Submit するまで URL に反映しない）
  const [draftQ, setDraftQ] = useState(q);
  const [draftFrom, setDraftFrom] = useState(fromDate);
  const [draftTo, setDraftTo] = useState(toDate);
  const [draftAiQ, setDraftAiQ] = useState(aiQ);

  // ブラウザ「戻る」などで URL が外から変わったとき下書きを同期
  useEffect(() => { setDraftQ(q); }, [q]);
  useEffect(() => { setDraftFrom(fromDate); }, [fromDate]);
  useEffect(() => { setDraftTo(toDate); }, [toDate]);
  useEffect(() => { setDraftAiQ(aiQ); }, [aiQ]);

  // ── keyword handlers ──────────────────────────────────────────────────────
  const handleKeywordSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSearch({
      q: draftQ || undefined,
      tags: selectedTags.length ? selectedTags : undefined,
      fromDate: draftFrom || undefined,
      toDate: draftTo || undefined,
    });
  };

  const toggleTag = (tag: string) => {
    const next = selectedTags.includes(tag)
      ? selectedTags.filter((t) => t !== tag)
      : [...selectedTags, tag];
    onSearch({
      q: draftQ || undefined,
      tags: next.length ? next : undefined,
      fromDate: draftFrom || undefined,
      toDate: draftTo || undefined,
    });
  };

  const handleReset = () => {
    setDraftQ("");
    setDraftFrom("");
    setDraftTo("");
    onReset();
  };

  // ── semantic handler ──────────────────────────────────────────────────────
  const handleSemanticSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (draftAiQ.trim()) onSemanticSearch(draftAiQ.trim());
  };

  const hasFilters = draftQ || selectedTags.length > 0 || draftFrom || draftTo;

  return (
    <div className="bg-white border border-stone-200 rounded-xl p-5 mb-6">
      {/* Mode toggle */}
      <div className="flex items-center justify-between mb-4">
        <span className="text-xs text-stone-400 font-medium">検索モード</span>
        <div className="flex gap-1 bg-stone-100 p-1 rounded-lg text-xs font-medium">
          <button
            type="button"
            onClick={() => onModeChange("keyword")}
            className={`px-3 py-1 rounded-md transition-all ${
              mode === "keyword"
                ? "bg-white shadow-sm text-stone-800"
                : "text-stone-400 hover:text-stone-600"
            }`}
          >
            キーワード
          </button>
          <button
            type="button"
            onClick={() => onModeChange("semantic")}
            className={`px-3 py-1 rounded-md transition-all ${
              mode === "semantic"
                ? "bg-white shadow-sm text-stone-800"
                : "text-stone-400 hover:text-stone-600"
            }`}
          >
            ✦ AI検索
          </button>
        </div>
      </div>

      {mode === "semantic" ? (
        <form onSubmit={handleSemanticSubmit} className="flex gap-2">
          <input
            type="text"
            value={draftAiQ}
            onChange={(e) => setDraftAiQ(e.target.value)}
            placeholder="例: 雨の日の作業記録、ランニングで達成感を感じた日..."
            className="flex-1 border border-stone-300 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-stone-400"
          />
          <button
            type="submit"
            disabled={!draftAiQ.trim()}
            className="bg-stone-800 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-stone-700 transition-colors disabled:opacity-40"
          >
            検索
          </button>
          {draftAiQ && (
            <button
              type="button"
              onClick={() => { setDraftAiQ(""); onReset(); }}
              className="border border-stone-300 px-3 py-2 rounded-lg text-sm text-stone-500 hover:bg-stone-50 transition-colors"
            >
              クリア
            </button>
          )}
        </form>
      ) : (
        <form onSubmit={handleKeywordSubmit} className="space-y-4">
          <div className="flex gap-2">
            <input
              type="text"
              value={draftQ}
              onChange={(e) => setDraftQ(e.target.value)}
              placeholder="キーワードで検索..."
              className="flex-1 border border-stone-300 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-stone-400"
            />
            <button
              type="submit"
              className="bg-stone-800 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-stone-700 transition-colors"
            >
              検索
            </button>
            {hasFilters && (
              <button
                type="button"
                onClick={handleReset}
                className="border border-stone-300 px-3 py-2 rounded-lg text-sm text-stone-500 hover:bg-stone-50 transition-colors"
              >
                クリア
              </button>
            )}
          </div>

          <div className="flex gap-3 items-center text-sm">
            <span className="text-stone-500 shrink-0">期間</span>
            <input
              type="date"
              value={draftFrom}
              onChange={(e) => setDraftFrom(e.target.value)}
              className="border border-stone-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-stone-400"
            />
            <span className="text-stone-400">〜</span>
            <input
              type="date"
              value={draftTo}
              onChange={(e) => setDraftTo(e.target.value)}
              className="border border-stone-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-stone-400"
            />
          </div>

          {allTags.length > 0 && (
            <div className="flex flex-wrap gap-1.5">
              {allTags.map((tag) => (
                <button
                  key={tag}
                  type="button"
                  onClick={() => toggleTag(tag)}
                  className={`text-xs px-2.5 py-1 rounded-full border transition-colors ${
                    selectedTags.includes(tag)
                      ? "bg-stone-800 text-white border-stone-800"
                      : "border-stone-300 text-stone-500 hover:border-stone-400"
                  }`}
                >
                  #{tag}
                </button>
              ))}
            </div>
          )}
        </form>
      )}
    </div>
  );
}
