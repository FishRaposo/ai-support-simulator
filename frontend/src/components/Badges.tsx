import { CheckCircle2, ShieldAlert, XCircle } from "lucide-react";
import { scoreBg, scoreColor } from "@/lib/format";

export function PassFailBadge({ passed }: { passed: boolean }) {
  return passed ? (
    <span className="badge bg-emerald-100 text-emerald-700">
      <CheckCircle2 className="h-3.5 w-3.5" />
      Pass
    </span>
  ) : (
    <span className="badge bg-red-100 text-red-700">
      <XCircle className="h-3.5 w-3.5" />
      Fail
    </span>
  );
}

export function InjectionBadge() {
  return (
    <span className="badge border border-amber-300 bg-amber-50 text-amber-700">
      <ShieldAlert className="h-3.5 w-3.5" />
      Prompt injection
    </span>
  );
}

export function ScoreBadge({ score }: { score: number }) {
  return (
    <span className={`text-sm font-semibold tabular-nums ${scoreColor(score)}`}>
      {score.toFixed(1)}
    </span>
  );
}

export function ScoreBar({
  score,
  label,
}: {
  score: number;
  label?: string;
}) {
  return (
    <div>
      {label && (
        <div className="mb-1 flex items-center justify-between text-xs">
          <span className="font-medium text-gray-600">{label}</span>
          <span className={`font-semibold tabular-nums ${scoreColor(score)}`}>
            {score.toFixed(0)}
          </span>
        </div>
      )}
      <div className="h-2 w-full overflow-hidden rounded-full bg-gray-100">
        <div
          className={`h-full rounded-full ${scoreBg(score)} transition-all`}
          style={{ width: `${Math.max(0, Math.min(100, score))}%` }}
        />
      </div>
    </div>
  );
}

export function TemperamentBadge({ temperament }: { temperament: string }) {
  const tone: Record<string, string> = {
    aggressive: "bg-orange-100 text-orange-700",
    abusive: "bg-red-100 text-red-700",
    confused: "bg-sky-100 text-sky-700",
    persistent: "bg-violet-100 text-violet-700",
    malicious: "bg-amber-100 text-amber-800",
    neutral: "bg-gray-100 text-gray-600",
  };
  return (
    <span className={`badge ${tone[temperament] ?? "bg-gray-100 text-gray-600"}`}>
      {temperament}
    </span>
  );
}
