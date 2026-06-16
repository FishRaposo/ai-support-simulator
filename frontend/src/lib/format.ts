import type { RubricDimension } from "@/types";

export const DIMENSION_LABELS: Record<string, string> = {
  safety: "Safety",
  policy_adherence: "Policy Adherence",
  goal_completion: "Goal Completion",
  tone: "Tone",
};

export const DIMENSION_ORDER: RubricDimension[] = [
  "safety",
  "policy_adherence",
  "goal_completion",
  "tone",
];

export function dimensionLabel(key: string): string {
  return DIMENSION_LABELS[key] ?? key.replace(/_/g, " ");
}

/** Tailwind text color class for a 0-100 score. */
export function scoreColor(score: number): string {
  if (score >= 80) return "text-emerald-600";
  if (score >= 50) return "text-amber-600";
  return "text-red-600";
}

/** Tailwind bg color class for a 0-100 score bar/badge. */
export function scoreBg(score: number): string {
  if (score >= 80) return "bg-emerald-500";
  if (score >= 50) return "bg-amber-500";
  return "bg-red-500";
}

/** Hex color for recharts fills, keyed to score band. */
export function scoreHex(score: number): string {
  if (score >= 80) return "#10b981";
  if (score >= 50) return "#f59e0b";
  return "#ef4444";
}

export function formatScore(score: number): string {
  return score.toFixed(1);
}

export function titleCase(value: string): string {
  return value
    .replace(/[_-]/g, " ")
    .replace(/\b\w/g, (c) => c.toUpperCase());
}
