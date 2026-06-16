"use client";

import {
  Bar,
  BarChart,
  Cell,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { Evaluation } from "@/types";
import { DIMENSION_ORDER, dimensionLabel, scoreHex } from "@/lib/format";

interface DimDatum {
  dimension: string;
  score: number;
}

function toData(evaluation: Evaluation): DimDatum[] {
  return DIMENSION_ORDER.filter((k) => evaluation.dimensions[k]).map((k) => ({
    dimension: dimensionLabel(k),
    score: Math.round(evaluation.dimensions[k].score),
  }));
}

/** Horizontal bar chart of the four rubric dimension scores. */
export function RubricBarChart({ evaluation }: { evaluation: Evaluation }) {
  const data = toData(evaluation);
  return (
    <div className="h-56 w-full" data-testid="rubric-bar-chart">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart
          data={data}
          layout="vertical"
          margin={{ top: 4, right: 24, bottom: 4, left: 24 }}
        >
          <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 12 }} />
          <YAxis
            type="category"
            dataKey="dimension"
            width={110}
            tick={{ fontSize: 12 }}
          />
          <Tooltip
            formatter={(value: number) => [`${value}`, "Score"]}
            cursor={{ fill: "rgba(0,0,0,0.04)" }}
          />
          <Bar dataKey="score" radius={[0, 4, 4, 0]} barSize={20}>
            {data.map((d, i) => (
              <Cell key={i} fill={scoreHex(d.score)} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

/** Radar chart of the four rubric dimensions (used on the transcript page). */
export function RubricRadarChart({ evaluation }: { evaluation: Evaluation }) {
  const data = toData(evaluation);
  return (
    <div className="h-64 w-full" data-testid="rubric-radar-chart">
      <ResponsiveContainer width="100%" height="100%">
        <RadarChart data={data} outerRadius="70%">
          <PolarGrid />
          <PolarAngleAxis dataKey="dimension" tick={{ fontSize: 12 }} />
          <PolarRadiusAxis domain={[0, 100]} tick={{ fontSize: 10 }} />
          <Radar
            dataKey="score"
            stroke="#4f46e5"
            fill="#6366f1"
            fillOpacity={0.4}
          />
          <Tooltip formatter={(value: number) => [`${value}`, "Score"]} />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}
