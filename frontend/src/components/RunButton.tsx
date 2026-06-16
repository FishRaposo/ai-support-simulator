"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { Loader2, Play } from "lucide-react";
import { apiClient } from "@/lib/api";
import type { RunSingleResponse } from "@/types";

/** Triggers POST /simulations/run for a single scenario, then routes to the
 *  resulting transcript. In demo mode it resolves against bundled data. */
export default function RunButton({
  scenario,
  label = "Run simulation",
  className = "btn-primary",
}: {
  scenario: string;
  label?: string;
  className?: string;
}) {
  const router = useRouter();
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function run() {
    setRunning(true);
    setError(null);
    try {
      const res = (await apiClient.runSimulation({
        scenario,
      })) as RunSingleResponse;
      if (res.run?.id) {
        router.push(`/simulations/${res.run.id}`);
      } else {
        router.push("/simulations");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Run failed");
      setRunning(false);
    }
  }

  return (
    <div className="flex flex-col gap-1">
      <button onClick={run} disabled={running} className={className}>
        {running ? (
          <Loader2 className="h-4 w-4 animate-spin" />
        ) : (
          <Play className="h-4 w-4" />
        )}
        {running ? "Running…" : label}
      </button>
      {error && <span className="text-xs text-red-600">{error}</span>}
    </div>
  );
}
