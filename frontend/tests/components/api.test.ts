import { describe, it, expect, beforeEach, afterEach, vi } from "vitest";
import { apiClient, ApiError } from "@/lib/api";
import { isDemoMode, setDemoMode } from "@/lib/demoMode";
import { MOCK_SCENARIOS } from "@/lib/mockData";

describe("apiClient demo-mode fallback", () => {
  beforeEach(() => {
    setDemoMode(false);
  });

  afterEach(() => {
    vi.restoreAllMocks();
    setDemoMode(false);
  });

  it("falls back to bundled mock scenarios when the backend is unreachable", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockRejectedValue(new TypeError("Failed to fetch"))
    );
    const scenarios = await apiClient.listScenarios();
    expect(scenarios).toEqual(MOCK_SCENARIOS);
    expect(isDemoMode()).toBe(true);
  });

  it("returns live data and stays out of demo mode on a successful response", async () => {
    const live = { scenarios: [{ name: "live_only" }] };
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: () => Promise.resolve(live),
      })
    );
    const scenarios = await apiClient.listScenarios();
    expect(scenarios).toEqual(live.scenarios);
    expect(isDemoMode()).toBe(false);
  });

  it("re-throws a backend error (404) instead of falling back", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        status: 404,
        statusText: "Not Found",
        json: () => Promise.resolve({ detail: "Scenario not found" }),
      })
    );
    await expect(apiClient.getSimulation("missing")).rejects.toBeInstanceOf(
      ApiError
    );
  });

  it("falls back to mock failure report when offline", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockRejectedValue(new TypeError("Failed to fetch"))
    );
    const report = await apiClient.failureReport();
    expect(report.total_simulations).toBeGreaterThan(0);
    expect(isDemoMode()).toBe(true);
  });

  it("falls back to mock comparison when offline", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockRejectedValue(new TypeError("Failed to fetch"))
    );
    const compare = await apiClient.compare({
      config_a: { name: "a" },
      config_b: { name: "b" },
    });
    expect(compare.per_scenario.length).toBeGreaterThan(0);
    expect(compare.overall_winner).toBeTruthy();
  });
});
