import { useEffect, useState } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import { getEntry, getRelated, updateEntry, deleteEntry } from "../api/client";
import type { Entry, RelatedEntry } from "../types";
import { MOOD_EMOJI, MOOD_LABEL } from "../types";
import TagInput from "../components/TagInput";
import MoodSelector from "../components/MoodSelector";

export default function EntryDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [entry, setEntry] = useState<Entry | null>(null);
  const [related, setRelated] = useState<RelatedEntry[]>([]);
  const [editing, setEditing] = useState(false);
  const [loading, setLoading] = useState(true);

  // Edit state
  const [editTitle, setEditTitle] = useState("");
  const [editContent, setEditContent] = useState("");
  const [editDate, setEditDate] = useState("");
  const [editMood, setEditMood] = useState<string | null>(null);
  const [editTags, setEditTags] = useState<string[]>([]);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!id) return;
    Promise.all([getEntry(id), getRelated(id)]).then(([e, r]) => {
      setEntry(e);
      setRelated(r);
      setLoading(false);
    });
  }, [id]);

  const startEdit = () => {
    if (!entry) return;
    setEditTitle(entry.title);
    setEditContent(entry.content);
    setEditDate(entry.date);
    setEditMood(entry.mood);
    setEditTags([...entry.tags]);
    setEditing(true);
  };

  const cancelEdit = () => setEditing(false);

  const handleSave = async () => {
    if (!id) return;
    setSaving(true);
    const updated = await updateEntry(id, {
      title: editTitle,
      content: editContent,
      date: editDate,
      mood: editMood,
      tags: editTags,
    });
    setEntry(updated);
    const r = await getRelated(id);
    setRelated(r);
    setEditing(false);
    setSaving(false);
  };

  const handleDelete = async () => {
    if (!id || !confirm("この日記を削除しますか？")) return;
    await deleteEntry(id);
    navigate("/");
  };

  if (loading) return <div className="text-center text-stone-400 py-20">読み込み中...</div>;
  if (!entry) return <div className="text-center text-stone-400 py-20">見つかりません</div>;

  return (
    <div className="max-w-2xl mx-auto">
      <button
        onClick={() => navigate(-1)}
        className="text-sm text-stone-400 hover:text-stone-600 mb-6 inline-block"
      >
        ← 一覧に戻る
      </button>

      <div className="bg-white border border-stone-200 rounded-xl p-6">
        {editing ? (
          /* ── Edit mode ── */
          <div className="space-y-4">
            <input
              type="date"
              value={editDate}
              onChange={(e) => setEditDate(e.target.value)}
              className="border border-stone-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-stone-400"
            />
            <input
              type="text"
              value={editTitle}
              onChange={(e) => setEditTitle(e.target.value)}
              className="w-full text-2xl font-bold border border-stone-300 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-stone-400"
            />
            <MoodSelector value={editMood} onChange={setEditMood} />
            <textarea
              value={editContent}
              onChange={(e) => setEditContent(e.target.value)}
              rows={12}
              className="w-full border border-stone-300 rounded-lg px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-stone-400 resize-none leading-relaxed"
            />
            <TagInput tags={editTags} onChange={setEditTags} />
            <div className="flex gap-3">
              <button
                onClick={handleSave}
                disabled={saving}
                className="bg-stone-800 text-white px-5 py-2 rounded-lg text-sm font-medium hover:bg-stone-700 transition-colors disabled:opacity-50"
              >
                {saving ? "保存中..." : "保存"}
              </button>
              <button
                onClick={cancelEdit}
                className="border border-stone-300 px-5 py-2 rounded-lg text-sm text-stone-500 hover:bg-stone-50 transition-colors"
              >
                キャンセル
              </button>
            </div>
          </div>
        ) : (
          /* ── View mode ── */
          <>
            <div className="flex items-start justify-between mb-1">
              <time className="text-sm text-stone-400">{entry.date}</time>
              <div className="flex gap-2">
                <button
                  onClick={startEdit}
                  className="text-sm text-stone-400 hover:text-stone-700 transition-colors"
                >
                  編集
                </button>
                <button
                  onClick={handleDelete}
                  className="text-sm text-red-400 hover:text-red-600 transition-colors"
                >
                  削除
                </button>
              </div>
            </div>

            <h1 className="text-2xl font-bold text-stone-800 mb-2 leading-snug">
              {entry.title}
              {entry.mood && (
                <span className="ml-2 text-2xl" title={MOOD_LABEL[entry.mood]}>
                  {MOOD_EMOJI[entry.mood]}
                </span>
              )}
            </h1>

            <div className="flex flex-wrap gap-1.5 mb-5">
              {entry.tags.map((tag) => (
                <span
                  key={tag}
                  className="bg-stone-100 text-stone-500 text-xs px-2.5 py-0.5 rounded-full"
                >
                  #{tag}
                </span>
              ))}
            </div>

            <p className="text-stone-700 leading-relaxed whitespace-pre-wrap">{entry.content}</p>
          </>
        )}
      </div>

      {/* Related entries — graph traversal result */}
      {related.length > 0 && (
        <div className="mt-8">
          <h2 className="text-sm font-semibold text-stone-500 mb-3 uppercase tracking-wide">
            関連する日記（グラフ探索）
          </h2>
          <div className="space-y-2">
            {related.map((r) => (
              <Link
                key={r.id}
                to={`/entries/${r.id}`}
                className="flex items-center justify-between bg-white border border-stone-200 rounded-lg px-4 py-3 hover:border-stone-300 hover:shadow-sm transition-all"
              >
                <div>
                  <span className="text-sm font-medium text-stone-700">{r.title}</span>
                  <div className="flex gap-1 mt-1">
                    {r.shared_tags.map((t) => (
                      <span key={t} className="text-xs text-stone-400 bg-stone-50 px-1.5 py-0.5 rounded">
                        #{t}
                      </span>
                    ))}
                  </div>
                </div>
                <div className="flex items-center gap-2 shrink-0 ml-3">
                  {r.mood && <span>{MOOD_EMOJI[r.mood]}</span>}
                  <time className="text-xs text-stone-400">{r.date}</time>
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
