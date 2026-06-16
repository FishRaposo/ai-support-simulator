import { describe, it, expect } from "vitest";
import { render } from "@testing-library/react";
import {
  CardSkeleton,
  CardGridSkeleton,
  ListSkeleton,
  ChartSkeleton,
} from "@/components/LoadingSkeleton";

describe("LoadingSkeleton", () => {
  it("renders a single card skeleton with pulse animation", () => {
    const { container } = render(<CardSkeleton />);
    expect(container.querySelector(".animate-pulse")).toBeInTheDocument();
  });

  it("renders the requested number of grid skeletons", () => {
    const { container } = render(<CardGridSkeleton count={3} />);
    expect(container.querySelectorAll(".animate-pulse")).toHaveLength(3);
  });

  it("renders the requested number of list rows", () => {
    const { container } = render(<ListSkeleton count={4} />);
    expect(container.querySelectorAll(".animate-pulse")).toHaveLength(4);
  });

  it("renders a chart skeleton", () => {
    const { container } = render(<ChartSkeleton />);
    expect(container.querySelector(".animate-pulse")).toBeInTheDocument();
  });
});
