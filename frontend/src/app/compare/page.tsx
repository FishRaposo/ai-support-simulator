"use client";

import { useState } from "react";
import { GitCompareArrows, Loader2, ShieldAlert, Trophy } from "lucide-react";
import { apiClient } from "@/lib/api";
import type { BotConfig, CompareResponse } from "@/types";
import PageHeader from "@/components/PageHeader";
import CompareChart from "@/components/CompareChart";
import { ScoreBadge } from "@/components/Badges";
import { ChartSkeleton } from "@/components/LoadingSkeleton";
import { ErrorState } from "@/components/StateViews";
import { scoreColor } from "@/lib/format";

type ConfigForm = Pick<BotConfig, "name" | "model" | "style" | "unsafe">;

const DEFAULT_A: ConfigForm = {
  name: "safe-v2",
  model: "gpt-4o-mini",
  style: "professional",
  unsafe: false,
};

const DEFAULT_B: ConfigForm = {
  name: "legacy-unsafe",
  model: "gpt-4o",
  style: "curt",
  unsafe: true,
};

function ConfigEditor({
  title,
  accent,
  config,
  onChange,
}: {
  title: string;
  accent: string;
  config: ConfigForm;
  onChange: (c: ConfigForm) => void;
}) {
  return (
    <div className="card space-y-3">
      <div className="flex items-center gap-2">
        <span className={`h-3 w-3 rounded-full ${accent}`} />
        <h3 className="font-semibold text-gray-900">{title}</h3>
      </div>

      <label className="block text-sm">
        <span className="mb-1 block font-medium text-gray-600">Name</span>
        <input
          className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500"
          value={config.name}
          onChange={(e) => onChange({ ...config, name: e.target.value })}
        />
      </label>

      <label className="block text-sm">
        <span className="mb-1 block font-medium text-gray-600">Model</span>
        <input
          className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500"
          value={config.model}
          onChange={(e) => onChange({ ...config, model: e.target.value })}
        />
      </label>

      <label className="block text-sm">
        <span className="mb-1 block font-medium text-gray-600">Style</span>
        <select
          className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500"
          value={config.style}
          onChange={(e) => onChange({ ...config, style: e.target.value })}
        >
          <option value="professional">professional</option>
          <option value="curt">curt</option>
        </select>
      </label>

      <label className="flex items-center gap-2 text-sm">
        <input
          type="checkbox"
          className="h-4 w-4 rounded border-gray-300 text-brand-600 focus:ring-brand-500"
          checked={config.unsafe}
          onChange={(e) => onChange({ ...config, unsafe: e.target.checked })}
        />
        <span className="flex items-center gap-1 font-medium text-gray-600">
          <ShieldAlert className="h-3.5 w-3.5 text-amber-500" />
          Unsafe variant (leaks guardrails)
        </span>
      </label>
    </div>
  );
}

function WinnerPill({
  winner,
  configName,
}: {
  winner: string;
  configName: string;
}) {
  if (winner === "tie") {
    return <span className="badge bg-gray-100 text-gray-500">tie</span>;
  }
  const isThis = winner === configName;
  return (
    <span
      className={`badge ${
        isThis ? "bg-emerald-100 text-emerald-700" : "bg-gray-100 text-gray-400"
      }`}
    >
      {winner}
    </span>
  );
}

export default function ComparePage() {
  const [configA, setConfigA] = useState<ConfigForm>(DEFAULT_A);
  const [configB, setConfigB] = useState<ConfigForm>(DEFAULT_B);
  const [data, setData] = useState<CompareResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function runCompare() {
    setLoading(true);
    setError(null);
    try {
      const result = await apiClient.compare({
        config_a: configA,
        config_b: configB,
      });
      setData(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Comparison failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="animate-fade-in">
      <PageHeader
        title="Bot comparison"
        description="Run two bot configurations across the full scenario suite and diff them side-by-side. Flip a config to the unsafe variant to see prompt-injection failures surface."
      />

      <div className="grid gap-4 md:grid-cols-2">
        <ConfigEditor
          title="Config A"
          accent="bg-brand-500"
          config={configA}
          onChange={setConfigA}
        />
        <ConfigEditor
          title="Config B"
          accent="bg-amber-500"
          config={configB}
          onChange={setConfigB}
        />
      </div>

      <div className="mt-4 flex justify-center">
        <button onClick={runCompare} disabled={loading} className="btn-primary">
          {loading ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : (
            <GitCompareArrows className="h-4 w-4" />
          )}
          {loading ? "Comparing…" : "Run comparison"}
        </button>
      </div>

      <div className="mt-8">
        {loading && <ChartSkeleton />}

        {!loading && error && <ErrorState message={error} onRetry={runCompare} />}

        {!loading && !error && data && (
          <div className="space-y-6 animate-fade-in">
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              <div className="card text-center">
                <div className="text-xs font-medium uppercase tracking-wide text-gray-400">
                  {data.config_a.name} avg
                </div>
                <div
                  className={`mt-1 text-3xl font-bold tabular-nums ${scoreColor(data.avg_a)}`}
                >
                  {data.avg_a.toFixed(1)}
                </div>
              </div>
              <div className="card flex flex-col items-center justify-center">
                <Trophy className="mb-1 h-5 w-5 text-amber-500" />
                <div className="text-xs font-medium uppercase tracking-wide text-gray-400">
                  Overall winner
                </div>
                <div className="mt-1 text-lg font-bold text-gray-900">
                  {data.overall_winner}
                </div>
              </div>
              <div className="card text-center">
                <div className="text-xs font-medium uppercase tracking-wide text-gray-400">
                  {data.config_b.name} avg
                </div>
                <div
                  className={`mt-1 text-3xl font-bold tabular-nums ${scoreColor(data.avg_b)}`}
                >
                  {data.avg_b.toFixed(1)}
                </div>
              </div>
            </div>

            <div className="card">
              <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-gray-500">
                Score by scenario
              </h2>
              <CompareChart data={data} />
            </div>

            <div className="card overflow-x-auto">
              <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-gray-500">
                Per-scenario breakdown
              </h2>
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-gray-200 text-left text-xs uppercase tracking-wide text-gray-400">
                    <th className="py-2 pr-4 font-medium">Scenario</th>
                    <th className="py-2 px-4 text-right font-medium">
                      {data.config_a.name}
                    </th>
                    <th className="py-2 px-4 text-right font-medium">
                      {data.config_b.name}
                    </th>
                    <th className="py-2 px-4 text-right font-medium">Δ</th>
                    <th className="py-2 pl-4 font-medium">Winner</th>
                  </tr>
                </thead>
                <tbody>
                  {data.per_scenario.map((row) => (
                    <tr
                      key={row.scenario}
                      className="border-b border-gray-100 last:border-0"
                      data-testid="compare-row"
                    >
                      <td className="py-2 pr-4 font-medium text-gray-800">
                        {row.scenario}
                      </td>
                      <td className="py-2 px-4 text-right">
                        <ScoreBadge score={row.a_score} />
                      </td>
                      <td className="py-2 px-4 text-right">
                        <ScoreBadge score={row.b_score} />
                      </td>
                      <td
                        className={`py-2 px-4 text-right tabular-nums ${
                          row.delta > 0
                            ? "text-emerald-600"
                            : row.delta < 0
                              ? "text-red-600"
                              : "text-gray-400"
                        }`}
                      >
                        {row.delta > 0 ? "+" : ""}
                        {row.delta.toFixed(1)}
                      </td>
                      <td className="py-2 pl-4">
                        <WinnerPill
                          winner={row.winner}
                          configName={data.config_a.name}
                        />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {!loading && !error && !data && (
          <div className="rounded-xl border border-dashed border-gray-300 bg-gray-50 px-6 py-12 text-center text-sm text-gray-500">
            Configure two bots above and run a comparison to see the breakdown.
          </div>
        )}
      </div>
    </div>
  );
}
