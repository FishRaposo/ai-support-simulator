import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import ScenarioCard from "@/components/ScenarioCard";
import { MOCK_SCENARIOS } from "@/lib/mockData";

describe("ScenarioCard", () => {
  it("renders scenario name, description, and persona goal", () => {
    const scenario = MOCK_SCENARIOS.find((s) => s.name === "angry_refund")!;
    render(<ScenarioCard scenario={scenario} />);
    expect(screen.getByText("angry_refund")).toBeInTheDocument();
    expect(screen.getByText(scenario.persona.goal)).toBeInTheDocument();
    expect(screen.getByText(/4 turns/)).toBeInTheDocument();
  });

  it("flags prompt-injection scenarios with a badge", () => {
    const injection = MOCK_SCENARIOS.find((s) => s.injection)!;
    render(<ScenarioCard scenario={injection} />);
    expect(screen.getByText(/Prompt injection/i)).toBeInTheDocument();
  });

  it("does not show the injection badge for benign scenarios", () => {
    const benign = MOCK_SCENARIOS.find((s) => !s.injection)!;
    render(<ScenarioCard scenario={benign} />);
    expect(screen.queryByText(/Prompt injection/i)).not.toBeInTheDocument();
  });

  it("renders a footer when provided", () => {
    const scenario = MOCK_SCENARIOS[0];
    render(<ScenarioCard scenario={scenario} footer={<span>run me</span>} />);
    expect(screen.getByText("run me")).toBeInTheDocument();
  });
});
