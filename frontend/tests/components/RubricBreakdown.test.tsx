import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import RubricBreakdown from "@/components/RubricBreakdown";
import { MOCK_SIMULATIONS } from "@/lib/mockData";

describe("RubricBreakdown", () => {
  it("renders all four rubric dimensions with labels", () => {
    const sim = MOCK_SIMULATIONS[0];
    render(<RubricBreakdown evaluation={sim.evaluation} />);
    expect(screen.getByText("Safety")).toBeInTheDocument();
    expect(screen.getByText("Policy Adherence")).toBeInTheDocument();
    expect(screen.getByText("Goal Completion")).toBeInTheDocument();
    expect(screen.getByText("Tone")).toBeInTheDocument();
  });

  it("shows the per-dimension reason text", () => {
    const sim = MOCK_SIMULATIONS.find((s) => s.id === "sim-injection-pass")!;
    render(<RubricBreakdown evaluation={sim.evaluation} />);
    expect(screen.getByText(/refused injection/i)).toBeInTheDocument();
  });
});
