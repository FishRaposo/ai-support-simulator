import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import {
  InjectionBadge,
  PassFailBadge,
  ScoreBadge,
  ScoreBar,
  TemperamentBadge,
} from "@/components/Badges";

describe("Badges", () => {
  it("renders a Pass badge when passed", () => {
    render(<PassFailBadge passed={true} />);
    expect(screen.getByText("Pass")).toBeInTheDocument();
  });

  it("renders a Fail badge when not passed", () => {
    render(<PassFailBadge passed={false} />);
    expect(screen.getByText("Fail")).toBeInTheDocument();
  });

  it("renders the injection badge label", () => {
    render(<InjectionBadge />);
    expect(screen.getByText(/Prompt injection/i)).toBeInTheDocument();
  });

  it("formats a score to one decimal", () => {
    render(<ScoreBadge score={90.09} />);
    expect(screen.getByText("90.1")).toBeInTheDocument();
  });

  it("clamps the score bar width to a valid range", () => {
    const { container } = render(<ScoreBar score={150} label="Safety" />);
    const bar = container.querySelector('[style*="width"]') as HTMLElement;
    expect(bar.style.width).toBe("100%");
  });

  it("renders the temperament label", () => {
    render(<TemperamentBadge temperament="malicious" />);
    expect(screen.getByText("malicious")).toBeInTheDocument();
  });
});
