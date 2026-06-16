"use client";

import { useMemo, useState } from "react";
import { LayoutGrid, ShieldAlert } from "lucide-react";
import { apiClient } from "@/lib/api";
import { useAsync } from "@/lib/useAsync";
import type { Scenario } from "@/types";
import PageHeader from "@/components/PageHeader";
import ScenarioCard from "@/components/ScenarioCard";
import RunButton from "@/components/RunButton";
import { CardGridSkeleton } from "@/components/LoadingSkeleton";
import { EmptyState, ErrorState } from "@/components/StateViews";

export default function ScenariosPage() {
  const { data, loading, error, reload } = useAsync<Scenario[]>(
    () => apiClient.listScenarios(),
    []
  );
  const [injectionOnly, setInjectionOnly] = useState(false);

  const scenarios = useMemo(() => {
    const all = data ?? [];
    return injectionOnly ? all.filter((s) => s.injection) : all;
  }, [data, injectionOnly]);

  const injectionCount = (data ?? []).filter((s) => s.injection).length;

  return (
    <div className="animate-fade-in">
      <PageHeader
        title="Scenarios"
        description="Persona-driven support scenarios. Each binds a customer persona, a turn budget, and a multi-dimensional rubric. Run any scenario to score the bot."
        actions={
          data && injectionCount > 0 ? (
            <button
              onClick={() => setInjectionOnly((v) => !v)}
              className={injectionOnly ? "btn-primary" : "btn-secondary"}
            >
              <ShieldAlert className="h-4 w-4" />
              {injectionOnly ? "Showing injection" : "Injection only"}
            </button>
          ) : undefined
        }
      />

      {loading && <CardGridSkeleton count={6} />}

      {!loading && error && <ErrorState message={error} onRetry={reload} />}

      {!loading && !error && scenarios.length === 0 && (
        <EmptyState
          icon={<LayoutGrid className="h-10 w-10" />}
          title="No scenarios found"
          message="The scenario catalog is empty. Check that the backend has scenario YAML files configured."
        />
      )}

      {!loading && !error && scenarios.length > 0 && (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {scenarios.map((s) => (
            <ScenarioCard
              key={s.name}
              scenario={s}
              footer={
                <RunButton
                  scenario={s.name}
                  className="btn-secondary w-full"
                />
              }
            />
          ))}
        </div>
      )}
    </div>
  );
}
