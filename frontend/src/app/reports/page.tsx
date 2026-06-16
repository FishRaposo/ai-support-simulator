"use client";

import { AlertTriangle, BarChart3, CheckCircle2 } from "lucide-react";
import { apiClient } from "@/lib/api";
import { useAsync } from "@/lib/useAsync";
import type { FailureReport } from "@/types";
import PageHeader from "@/components/PageHeader";
import { CountBarChart, PassFailDonut } from "@/components/FailureCharts";
import { CardSkeleton } from "@/components/LoadingSkeleton";
import { EmptyState, ErrorState } from "@/components/StateViews";

function StatTile({
  label,
  value,
  tone = "default",
}: {
  label: string;
  value: string;
  tone?: "default" | "good" | "bad";
}) {
  const color =
    tone === "good"
      ? "text-emerald-600"
      : tone === "bad"
        ? "text-red-600"
        : "text-gray-900";
  return (
    <div className="card py-4">
      <div className="text-xs font-medium uppercase tracking-wide text-gray-400">
        {label}
      </div>
      <div className={`mt-1 text-2xl font-bold tabular-nums ${color}`}>
        {value}
      </div>
    </div>
  );
}

export default function ReportsPage() {
  const { data, loading, error, reload } = useAsync<FailureReport>(
    () => apiClient.failureReport(),
    []
  );

  return (
    <div className="animate-fade-in">
      <PageHeader
        title="Failure analysis"
        description="Aggregate failure-analysis report over every persisted simulation: failure rate, and breakdowns by rubric dimension, scenario, and root-cause reason."
      />

      {loading && (
        <div className="grid gap-4 md:grid-cols-2">
          <CardSkeleton />
          <CardSkeleton />
          <CardSkeleton />
          <CardSkeleton />
        </div>
      )}

      {!loading && error && <ErrorState message={error} onRetry={reload} />}

      {!loading && !error && data && data.total_simulations === 0 && (
        <EmptyState
          icon={<BarChart3 className="h-10 w-10" />}
          title="No data to analyze"
          message="Run some simulations first — the failure report aggregates over persisted runs."
        />
      )}

      {!loading && !error && data && data.total_simulations > 0 && (
        <div className="space-y-6">
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
            <StatTile
              label="Total runs"
              value={String(data.total_simulations)}
            />
            <StatTile
              label="Failures"
              value={String(data.total_failures)}
              tone={data.total_failures > 0 ? "bad" : "good"}
            />
            <StatTile
              label="Failure rate"
              value={`${(data.failure_rate * 100).toFixed(1)}%`}
              tone={data.failure_rate > 0 ? "bad" : "good"}
            />
            <StatTile
              label="Pass rate"
              value={`${((1 - data.failure_rate) * 100).toFixed(1)}%`}
              tone="good"
            />
          </div>

          {data.total_failures === 0 ? (
            <div className="card flex items-center gap-3 border-emerald-200 bg-emerald-50">
              <CheckCircle2 className="h-6 w-6 text-emerald-500" />
              <div>
                <p className="font-semibold text-emerald-800">
                  No failures recorded
                </p>
                <p className="text-sm text-emerald-700">
                  All {data.total_simulations} persisted runs passed their
                  rubric. Try the legacy-unsafe bot on the Compare page to see a
                  failure surface.
                </p>
              </div>
            </div>
          ) : (
            <div className="grid gap-6 lg:grid-cols-2">
              <div className="card">
                <h2 className="mb-2 text-sm font-semibold uppercase tracking-wide text-gray-500">
                  Pass vs fail
                </h2>
                <PassFailDonut
                  total={data.total_simulations}
                  failures={data.total_failures}
                />
              </div>

              <div className="card">
                <h2 className="mb-2 text-sm font-semibold uppercase tracking-wide text-gray-500">
                  Failures by dimension
                </h2>
                <CountBarChart
                  counts={data.failures_by_dimension}
                  dimensionLabels
                />
              </div>

              <div className="card">
                <h2 className="mb-2 text-sm font-semibold uppercase tracking-wide text-gray-500">
                  Failures by scenario
                </h2>
                <CountBarChart counts={data.failures_by_scenario} />
              </div>

              <div className="card">
                <h2 className="mb-3 flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-gray-500">
                  <AlertTriangle className="h-4 w-4 text-amber-500" />
                  Top failure reasons
                </h2>
                <ul className="space-y-2">
                  {Object.entries(data.top_failure_reasons).map(
                    ([reason, count]) => (
                      <li
                        key={reason}
                        className="flex items-center justify-between gap-3 rounded-lg bg-gray-50 px-3 py-2 text-sm"
                      >
                        <code className="break-all text-gray-700">{reason}</code>
                        <span className="badge shrink-0 bg-red-100 text-red-700">
                          {count}×
                        </span>
                      </li>
                    )
                  )}
                </ul>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
