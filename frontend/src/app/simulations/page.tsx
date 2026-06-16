"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { ChevronRight, Loader2, ListChecks, Play } from "lucide-react";
import { apiClient } from "@/lib/api";
import { useAsync } from "@/lib/useAsync";
import type { SimulationSummary } from "@/types";
import PageHeader from "@/components/PageHeader";
import { PassFailBadge, ScoreBadge } from "@/components/Badges";
import { ListSkeleton } from "@/components/LoadingSkeleton";
import { EmptyState, ErrorState } from "@/components/StateViews";

function StatTile({ label, value }: { label: string; value: string }) {
  return (
    <div className="card py-4">
      <div className="text-xs font-medium uppercase tracking-wide text-gray-400">
        {label}
      </div>
      <div className="mt-1 text-2xl font-bold tabular-nums text-gray-900">
        {value}
      </div>
    </div>
  );
}

export default function SimulationsPage() {
  const router = useRouter();
  const { data, loading, error, reload } = useAsync<SimulationSummary[]>(
    () => apiClient.listSimulations(),
    []
  );
  const [running, setRunning] = useState(false);

  const sims = data ?? [];
  const passCount = sims.filter((s) => s.passed).length;
  const avg =
    sims.length > 0
      ? sims.reduce((a, s) => a + s.overall_score, 0) / sims.length
      : 0;

  async function runAll() {
    setRunning(true);
    try {
      await apiClient.runSimulation({});
      reload();
    } finally {
      setRunning(false);
    }
  }

  return (
    <div className="animate-fade-in">
      <PageHeader
        title="Simulations"
        description="Every persisted run with its pass/fail verdict and overall rubric score. Open a run to read the transcript and per-dimension breakdown."
        actions={
          <button onClick={runAll} disabled={running} className="btn-primary">
            {running ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Play className="h-4 w-4" />
            )}
            {running ? "Running all…" : "Run all scenarios"}
          </button>
        }
      />

      {!loading && !error && sims.length > 0 && (
        <div className="mb-6 grid grid-cols-2 gap-4 sm:grid-cols-4">
          <StatTile label="Total runs" value={String(sims.length)} />
          <StatTile label="Passed" value={`${passCount}/${sims.length}`} />
          <StatTile
            label="Pass rate"
            value={`${sims.length ? Math.round((passCount / sims.length) * 100) : 0}%`}
          />
          <StatTile label="Avg score" value={avg.toFixed(1)} />
        </div>
      )}

      {loading && <ListSkeleton count={6} />}

      {!loading && error && <ErrorState message={error} onRetry={reload} />}

      {!loading && !error && sims.length === 0 && (
        <EmptyState
          icon={<ListChecks className="h-10 w-10" />}
          title="No simulations yet"
          message="Run a scenario to generate your first transcript and rubric scores."
          action={
            <button onClick={runAll} className="btn-primary">
              <Play className="h-4 w-4" />
              Run all scenarios
            </button>
          }
        />
      )}

      {!loading && !error && sims.length > 0 && (
        <div className="space-y-3">
          {sims.map((sim) => (
            <button
              key={sim.id}
              onClick={() => router.push(`/simulations/${sim.id}`)}
              className="card flex w-full items-center justify-between gap-4 text-left transition-shadow hover:shadow-md"
              data-testid="simulation-row"
            >
              <div className="min-w-0">
                <div className="flex items-center gap-2">
                  <span className="truncate font-semibold text-gray-900">
                    {sim.scenario}
                  </span>
                  <PassFailBadge passed={sim.passed} />
                </div>
                <div className="mt-1 text-xs text-gray-500">
                  persona {sim.persona} · config{" "}
                  <code className="rounded bg-gray-100 px-1">
                    {sim.bot_config}
                  </code>{" "}
                  · {sim.turns} turns
                </div>
              </div>
              <div className="flex items-center gap-4">
                <div className="text-right">
                  <ScoreBadge score={sim.overall_score} />
                  <div className="text-[10px] uppercase tracking-wide text-gray-400">
                    overall
                  </div>
                </div>
                <ChevronRight className="h-5 w-5 text-gray-300" />
              </div>
            </button>
          ))}
        </div>
      )}

      <p className="mt-6 text-center text-xs text-gray-400">
        Looking for a single scenario?{" "}
        <Link href="/scenarios" className="text-brand-600 hover:underline">
          Browse the scenario catalog
        </Link>
        .
      </p>
    </div>
  );
}
