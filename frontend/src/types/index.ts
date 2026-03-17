export interface Entry {
  id: string;
  title: string;
  content: string;
  mood: string | null;
  date: string;
  created_at: string;
  tags: string[];
}

export interface SemanticEntry extends Entry {
  score: number;
}

export interface RelatedEntry {
  id: string;
  title: string;
  date: string;
  mood: string | null;
  shared_tags: string[];
}

export type Mood = "great" | "good" | "neutral" | "bad" | "terrible";

export const MOOD_EMOJI: Record<string, string> = {
  great: "😄",
  good: "🙂",
  neutral: "😐",
  bad: "😔",
  terrible: "😢",
};

export const MOOD_LABEL: Record<string, string> = {
  great: "最高",
  good: "良い",
  neutral: "普通",
  bad: "悪い",
  terrible: "最悪",
};
