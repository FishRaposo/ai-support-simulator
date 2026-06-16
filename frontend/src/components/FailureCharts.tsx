"use client";

import {
  Bar,
  BarChart,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { dimensionLabel } from "@/lib/format";

const PIE_COLORS = ["#10b981", "#ef4444"];

/** Pass vs fail donut from total runs/failures. */
export function PassFailDonut({
  total,
  failures,
}: {
  total: number;
  failures: number;
}) {
  const passed = Math.max(0, total - failures);
  const data = [
    { name: "Passed", value: passed },
    { name: "Failed", value: failures },
  ];
  return (
    <div className="h-56 w-full" data-testid="passfail-donut">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={data}
            dataKey="value"
            nameKey="name"
            innerRadius="55%"
            outerRadius="80%"
            paddingAngle={2}
          >
            {data.map((_, i) => (
              <Cell key={i} fill={PIE_COLORS[i]} />
            ))}
          </Pie>
          <Tooltip formatter={(v: number, n) => [`${v}`, n as string]} />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}

/** Generic horizontal bar chart from a Record<string, number>. */
export function CountBarChart({
  counts,
  dimensionLabels = false,
}: {
  counts: Record<string, number>;
  dimensionLabels?: boolean;
}) {
  const data = Object.entries(counts).map(([key, value]) => ({
    name: dimensionLabels ? dimensionLabel(key) : key,
    value,
  }));
  if (data.length === 0) {
    return (
      <p className="py-10 text-center text-sm text-gray-400">
        No failures recorded.
      </p>
    );
  }
  return (
    <div
      className="w-full"
      style={{ height: Math.max(120, data.length * 44) }}
      data-testid="count-bar-chart"
    >
      <ResponsiveContainer width="100%" height="100%">
        <BarChart
          data={data}
          layout="vertical"
          margin={{ top: 4, right: 24, bottom: 4, left: 8 }}
        >
          <XAxis type="number" allowDecimals={false} tick={{ fontSize: 12 }} />
          <YAxis
            type="category"
            dataKey="name"
            width={150}
            tick={{ fontSize: 11 }}
          />
          <Tooltip
            formatter={(v: number) => [`${v}`, "Failures"]}
            cursor={{ fill: "rgba(0,0,0,0.04)" }}
          />
          <Bar dataKey="value" radius={[0, 4, 4, 0]} barSize={18} fill="#ef4444" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
