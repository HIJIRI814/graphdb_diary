import { Link } from "react-router-dom";
import type { Entry } from "../types";
import { MOOD_EMOJI } from "../types";

interface Props {
  entry: Entry;
  score?: number;
}

export default function EntryCard({ entry, score }: Props) {
  const preview = entry.content.slice(0, 120) + (entry.content.length > 120 ? "…" : "");

  return (
    <Link
      to={`/entries/${entry.id}`}
      className="block bg-white border border-stone-200 rounded-xl p-5 hover:border-stone-300 hover:shadow-sm transition-all"
    >
      <div className="flex items-start justify-between gap-2 mb-2">
        <h2 className="font-semibold text-stone-800 text-lg leading-snug flex-1">
          {entry.title}
        </h2>
        {entry.mood && (
          <span className="text-xl shrink-0" title={entry.mood}>
            {MOOD_EMOJI[entry.mood]}
          </span>
        )}
      </div>

      <p className="text-stone-500 text-sm mb-3 leading-relaxed">{preview}</p>

      <div className="flex items-center justify-between">
        <div className="flex flex-wrap gap-1">
          {entry.tags.map((tag) => (
            <span
              key={tag}
              className="bg-stone-100 text-stone-500 text-xs px-2 py-0.5 rounded-md"
            >
              #{tag}
            </span>
          ))}
        </div>
        <div className="flex items-center gap-2 shrink-0 ml-2">
          {score !== undefined && (
            <span className="text-xs bg-stone-100 text-stone-500 px-2 py-0.5 rounded-md">
              {Math.round(score * 100)}%
            </span>
          )}
          <time className="text-xs text-stone-400">{entry.date}</time>
        </div>
      </div>
    </Link>
  );
}
