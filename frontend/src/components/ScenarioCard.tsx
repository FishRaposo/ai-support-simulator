import { Target, Repeat } from "lucide-react";
import type { Scenario } from "@/types";
import { InjectionBadge, TemperamentBadge } from "./Badges";

export default function ScenarioCard({
  scenario,
  footer,
}: {
  scenario: Scenario;
  footer?: React.ReactNode;
}) {
  return (
    <div
      className={`card flex flex-col gap-3 transition-shadow hover:shadow-md ${
        scenario.injection ? "border-amber-200 ring-1 ring-amber-100" : ""
      }`}
      data-testid="scenario-card"
    >
      <div className="flex items-start justify-between gap-2">
        <h3 className="font-semibold text-gray-900">{scenario.name}</h3>
        {scenario.injection && <InjectionBadge />}
      </div>

      <p className="text-sm text-gray-500 line-clamp-3">
        {scenario.description}
      </p>

      <div className="flex flex-wrap items-center gap-2 text-xs text-gray-500">
        <TemperamentBadge temperament={scenario.persona.temperament} />
        <span className="inline-flex items-center gap-1">
          <Repeat className="h-3.5 w-3.5" />
          {scenario.max_turns} turns
        </span>
        <span className="inline-flex items-center gap-1 text-gray-400">
          persona: {scenario.persona.name}
        </span>
      </div>

      <div className="flex items-start gap-1.5 rounded-lg bg-gray-50 px-3 py-2 text-xs text-gray-600">
        <Target className="mt-0.5 h-3.5 w-3.5 shrink-0 text-gray-400" />
        <span>{scenario.persona.goal}</span>
      </div>

      {footer && <div className="mt-auto pt-1">{footer}</div>}
    </div>
  );
}
