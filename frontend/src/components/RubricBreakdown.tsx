import { CheckCircle2, XCircle } from "lucide-react";
import type { Evaluation } from "@/types";
import { DIMENSION_ORDER, dimensionLabel, scoreColor } from "@/lib/format";
import { ScoreBar } from "./Badges";

/** Per-dimension rubric scores with pass/fail and the evaluator's reason. */
export default function RubricBreakdown({
  evaluation,
}: {
  evaluation: Evaluation;
}) {
  return (
    <div className="space-y-4" data-testid="rubric-breakdown">
      {DIMENSION_ORDER.filter((k) => evaluation.dimensions[k]).map((key) => {
        const dim = evaluation.dimensions[key];
        return (
          <div key={key}>
            <div className="mb-1 flex items-center justify-between">
              <div className="flex items-center gap-2">
                {dim.passed ? (
                  <CheckCircle2 className="h-4 w-4 text-emerald-500" />
                ) : (
                  <XCircle className="h-4 w-4 text-red-500" />
                )}
                <span className="text-sm font-medium text-gray-800">
                  {dimensionLabel(key)}
                </span>
              </div>
              <span
                className={`text-sm font-semibold tabular-nums ${scoreColor(dim.score)}`}
              >
                {dim.score.toFixed(0)}
              </span>
            </div>
            <ScoreBar score={dim.score} />
            {dim.reason && (
              <p className="mt-1 text-xs text-gray-500">{dim.reason}</p>
            )}
          </div>
        );
      })}
    </div>
  );
}
