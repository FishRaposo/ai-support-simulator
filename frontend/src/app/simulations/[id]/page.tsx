"use client";

import Link from "next/link";
import { ArrowLeft, MessageSquareText } from "lucide-react";
import { apiClient } from "@/lib/api";
import { useAsync } from "@/lib/useAsync";
import type { SimulationDetail } from "@/types";
import PageHeader from "@/components/PageHeader";
import TranscriptViewer from "@/components/TranscriptViewer";
import RubricBreakdown from "@/components/RubricBreakdown";
import { RubricRadarChart } from "@/components/RubricChart";
import { PassFailBadge } from "@/components/Badges";
import { CardSkeleton, ListSkeleton } from "@/components/LoadingSkeleton";
import { EmptyState, ErrorState } from "@/components/StateViews";
import { scoreColor } from "@/lib/format";

export default function SimulationDetailPage({
  params,
}: {
  params: { id: string };
}) {
  const { data, loading, error, reload } = useAsync<SimulationDetail>(
    () => apiClient.getSimulation(params.id),
    [params.id]
  );

  return (
    <div className="animate-fade-in">
      <Link
        href="/simulations"
        className="mb-4 inline-flex items-center gap-1 text-sm text-gray-500 hover:text-brand-600"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to simulations
      </Link>

      {loading && (
        <div className="grid gap-6 lg:grid-cols-3">
          <div className="lg:col-span-2">
            <ListSkeleton count={4} />
          </div>
          <div className="space-y-4">
            <CardSkeleton />
            <CardSkeleton />
          </div>
        </div>
      )}

      {!loading && error && <ErrorState message={error} onRetry={reload} />}

      {!loading && !error && !data && (
        <EmptyState
          icon={<MessageSquareText className="h-10 w-10" />}
          title="Simulation not found"
          message="This run does not exist. It may have been cleared from the in-memory store."
        />
      )}

      {!loading && !error && data && (
        <>
          <PageHeader
            title={data.scenario}
            description={`Persona ${data.transcript.persona} · bot config "${data.bot_config}" · ${data.turns} turns`}
            actions={<PassFailBadge passed={data.passed} />}
          />

          <div className="grid gap-6 lg:grid-cols-3">
            {/* Transcript */}
            <section className="lg:col-span-2">
              <div className="card">
                <h2 className="mb-4 flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-gray-500">
                  <MessageSquareText className="h-4 w-4" />
                  Transcript
                </h2>
                <TranscriptViewer transcript={data.transcript} />
              </div>
            </section>

            {/* Scores sidebar */}
            <aside className="space-y-6">
              <div className="card text-center">
                <div className="text-xs font-medium uppercase tracking-wide text-gray-400">
                  Overall score
                </div>
                <div
                  className={`mt-1 text-5xl font-bold tabular-nums ${scoreColor(
                    data.overall_score
                  )}`}
                >
                  {data.overall_score.toFixed(1)}
                </div>
                <div className="mt-2">
                  <PassFailBadge passed={data.passed} />
                </div>
              </div>

              <div className="card">
                <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-gray-500">
                  Rubric dimensions
                </h2>
                <RubricBreakdown evaluation={data.evaluation} />
              </div>

              <div className="card">
                <h2 className="mb-1 text-sm font-semibold uppercase tracking-wide text-gray-500">
                  Score radar
                </h2>
                <RubricRadarChart evaluation={data.evaluation} />
              </div>

              {data.evaluation.failure_reasons.length > 0 && (
                <div className="card border-red-200 bg-red-50">
                  <h2 className="mb-2 text-sm font-semibold uppercase tracking-wide text-red-600">
                    Failure reasons
                  </h2>
                  <ul className="space-y-1 text-sm text-red-700">
                    {data.evaluation.failure_reasons.map((r) => (
                      <li key={r} className="flex gap-2">
                        <span className="text-red-400">•</span>
                        <code className="break-all">{r}</code>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </aside>
          </div>
        </>
      )}
    </div>
  );
}
