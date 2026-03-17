import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { createEntry } from "../api/client";
import TagInput from "../components/TagInput";
import MoodSelector from "../components/MoodSelector";

export default function NewEntry() {
  const navigate = useNavigate();
  const today = new Date().toISOString().slice(0, 10);

  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [date, setDate] = useState(today);
  const [mood, setMood] = useState<string | null>(null);
  const [tags, setTags] = useState<string[]>([]);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim() || !content.trim()) {
      setError("タイトルと本文は必須です");
      return;
    }
    setSaving(true);
    try {
      const entry = await createEntry({ title, content, date, mood, tags });
      navigate(`/entries/${entry.id}`);
    } catch (err) {
      setError(String(err));
      setSaving(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold text-stone-700 mb-6">新しい日記</h1>

      <form onSubmit={handleSubmit} className="space-y-5">
        {/* Date */}
        <div>
          <label className="block text-sm font-medium text-stone-600 mb-1">日付</label>
          <input
            type="date"
            value={date}
            onChange={(e) => setDate(e.target.value)}
            className="border border-stone-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-stone-400"
          />
        </div>

        {/* Title */}
        <div>
          <label className="block text-sm font-medium text-stone-600 mb-1">タイトル</label>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="今日のタイトル"
            className="w-full border border-stone-300 rounded-lg px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-stone-400"
          />
        </div>

        {/* Mood */}
        <div>
          <label className="block text-sm font-medium text-stone-600 mb-2">気分</label>
          <MoodSelector value={mood} onChange={setMood} />
        </div>

        {/* Content */}
        <div>
          <label className="block text-sm font-medium text-stone-600 mb-1">本文</label>
          <textarea
            value={content}
            onChange={(e) => setContent(e.target.value)}
            placeholder="今日はどんな一日でしたか？"
            rows={10}
            className="w-full border border-stone-300 rounded-lg px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-stone-400 resize-none leading-relaxed"
          />
        </div>

        {/* Tags */}
        <div>
          <label className="block text-sm font-medium text-stone-600 mb-1">タグ</label>
          <TagInput tags={tags} onChange={setTags} />
        </div>

        {error && <p className="text-red-500 text-sm">{error}</p>}

        <div className="flex gap-3 pt-2">
          <button
            type="submit"
            disabled={saving}
            className="bg-stone-800 text-white px-6 py-2.5 rounded-lg text-sm font-medium hover:bg-stone-700 transition-colors disabled:opacity-50"
          >
            {saving ? "保存中..." : "保存する"}
          </button>
          <button
            type="button"
            onClick={() => navigate("/")}
            className="border border-stone-300 px-6 py-2.5 rounded-lg text-sm text-stone-500 hover:bg-stone-50 transition-colors"
          >
            キャンセル
          </button>
        </div>
      </form>
    </div>
  );
}
