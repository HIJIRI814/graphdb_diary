import { MOOD_EMOJI, MOOD_LABEL } from "../types";

const MOODS = ["great", "good", "neutral", "bad", "terrible"] as const;

interface Props {
  value: string | null;
  onChange: (mood: string | null) => void;
}

export default function MoodSelector({ value, onChange }: Props) {
  return (
    <div className="flex gap-2">
      {MOODS.map((mood) => (
        <button
          key={mood}
          type="button"
          onClick={() => onChange(value === mood ? null : mood)}
          title={MOOD_LABEL[mood]}
          className={`flex flex-col items-center gap-0.5 px-3 py-2 rounded-lg border text-sm transition-colors ${
            value === mood
              ? "border-stone-400 bg-stone-100 font-medium"
              : "border-stone-200 hover:border-stone-300 hover:bg-stone-50"
          }`}
        >
          <span className="text-xl">{MOOD_EMOJI[mood]}</span>
          <span className="text-xs text-stone-500">{MOOD_LABEL[mood]}</span>
        </button>
      ))}
    </div>
  );
}
