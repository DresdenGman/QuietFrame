import type { Answer } from "../data";

/**
 * Ask in demo mode only holds a fixed set of prepared questions.
 * It answers a question only when it is one of them. Otherwise it names
 * the closest prepared question (the user chooses to open it) or says
 * nothing matched. It never shows another question's answer as if it
 * answered the one that was asked.
 */
export type AskMatch =
  | { kind: "exact"; answer: Answer }
  | { kind: "closest"; answer: Answer; overlap: number }
  | { kind: "none" };

/** Share of the asked question's content words that a prepared question must contain. */
export const CLOSEST_MIN = 0.5;

const STOPWORDS = new Set([
  "a", "an", "the", "i", "my", "me", "is", "are", "was", "were", "do", "did", "does",
  "to", "of", "in", "on", "at", "for", "with", "and", "or", "it", "this", "that",
  "what", "where", "when", "who", "how", "which", "why", "have", "has", "had", "today",
]);

export function normalize(text: string): string {
  return text.toLowerCase().replace(/[^\p{L}\p{N}\s]/gu, " ").replace(/\s+/g, " ").trim();
}

function contentWords(text: string): string[] {
  return normalize(text).split(" ").filter((w) => w.length > 1 && !STOPWORDS.has(w));
}

export function matchQuestion(query: string, answers: Answer[]): AskMatch {
  const asked = normalize(query);
  if (!asked) return { kind: "none" };
  const exact = answers.find((a) => normalize(a.q) === asked);
  if (exact) return { kind: "exact", answer: exact };

  const wanted = [...new Set(contentWords(query))];
  if (wanted.length === 0) return { kind: "none" };
  let best: { answer: Answer; overlap: number } | null = null;
  for (const answer of answers) {
    const have = new Set(contentWords(answer.q));
    const overlap = wanted.filter((w) => have.has(w)).length / wanted.length;
    if (!best || overlap > best.overlap) best = { answer, overlap };
  }
  if (best && best.overlap >= CLOSEST_MIN) return { kind: "closest", ...best };
  return { kind: "none" };
}
