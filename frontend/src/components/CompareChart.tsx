"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { CompareResponse } from "@/types";

/** Grouped bar chart: config A vs config B score per scenario. */
export default function CompareChart({ data }: { data: CompareResponse }) {
  const chartData = data.per_scenario.map((row) => ({
    scenario: row.scenario,
    [data.config_a.name]: row.a_score,
    [data.config_b.name]: row.b_score,
  }));

  return (
    <div className="h-72 w-full" data-testid="compare-chart">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart
          data={chartData}
          margin={{ top: 8, right: 16, bottom: 40, left: 0 }}
        >
          <CartesianGrid strokeDasharray="3 3" vertical={false} />
          <XAxis
            dataKey="scenario"
            angle={-25}
            textAnchor="end"
            interval={0}
            height={60}
            tick={{ fontSize: 10 }}
          />
          <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
          <Tooltip cursor={{ fill: "rgba(0,0,0,0.04)" }} />
          <Legend />
          <Bar
            dataKey={data.config_a.name}
            fill="#6366f1"
            radius={[4, 4, 0, 0]}
          />
          <Bar
            dataKey={data.config_b.name}
            fill="#f59e0b"
            radius={[4, 4, 0, 0]}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
