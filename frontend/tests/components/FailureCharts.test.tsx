import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { CountBarChart, PassFailDonut } from "@/components/FailureCharts";
import { MOCK_FAILURE_REPORT } from "@/lib/mockData";

describe("FailureCharts", () => {
  it("renders a no-failures message for empty counts", () => {
    render(<CountBarChart counts={{}} />);
    expect(screen.getByText(/No failures recorded/i)).toBeInTheDocument();
  });

  it("renders a bar chart container for non-empty counts", () => {
    const { container } = render(
      <CountBarChart counts={MOCK_FAILURE_REPORT.failures_by_dimension} />
    );
    expect(
      container.querySelector('[data-testid="count-bar-chart"]')
    ).toBeInTheDocument();
  });

  it("renders the pass/fail donut container", () => {
    const { container } = render(
      <PassFailDonut total={7} failures={1} />
    );
    expect(
      container.querySelector('[data-testid="passfail-donut"]')
    ).toBeInTheDocument();
  });
});
