import { describe, it, expect, afterEach } from "vitest";
import { render, screen, act } from "@testing-library/react";
import DemoModeBanner, {
  DemoModePill,
} from "@/components/DemoModeBanner";
import { setDemoMode } from "@/lib/demoMode";

afterEach(() => setDemoMode(false));

describe("DemoModeBanner", () => {
  it("is hidden when not in demo mode", () => {
    setDemoMode(false);
    render(<DemoModeBanner />);
    expect(screen.queryByText(/Demo mode/i)).not.toBeInTheDocument();
  });

  it("appears once demo mode is activated", () => {
    render(<DemoModeBanner />);
    act(() => setDemoMode(true));
    expect(screen.getByText(/Demo mode/i)).toBeInTheDocument();
    expect(screen.getByText(/backend not reachable/i)).toBeInTheDocument();
  });

  it("renders the compact pill in demo mode", () => {
    setDemoMode(true);
    render(<DemoModePill />);
    expect(screen.getByText(/Demo mode/i)).toBeInTheDocument();
  });
});
