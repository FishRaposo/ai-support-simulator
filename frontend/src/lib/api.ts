import type {
  CompareRequest,
  CompareResponse,
  FailureReport,
  HealthCheck,
  RunRequest,
  RunResponse,
  RunSingleResponse,
  RunAllResponse,
  Scenario,
  ScenarioListResponse,
  SimulationDetail,
  SimulationListResponse,
  SimulationSummary,
} from "@/types";
import { setDemoMode } from "./demoMode";
import {
  MOCK_COMPARE,
  MOCK_FAILURE_REPORT,
  MOCK_SCENARIOS,
  MOCK_SIMULATIONS,
  mockSimulationById,
  mockSimulationSummaries,
} from "./mockData";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

/** Thrown when a request reaches the backend but the backend returns an error.
 *  These are surfaced to the user (e.g. a 404) rather than triggering the
 *  silent mock-data fallback, which is reserved for "backend unreachable". */
export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

class ApiClient {
  private baseUrl: string;

  constructor(baseUrl: string) {
    this.baseUrl = baseUrl;
  }

  private async request<T>(path: string, options: RequestInit = {}): Promise<T> {
    const url = `${this.baseUrl}${path}`;
    const response = await fetch(url, {
      headers: {
        "Content-Type": "application/json",
        ...options.headers,
      },
      ...options,
    });

    if (!response.ok) {
      const error = await response
        .json()
        .catch(() => ({ detail: response.statusText }));
      throw new ApiError(
        error.detail || `API error: ${response.status}`,
        response.status
      );
    }
    // A successful live response means we are NOT in demo mode.
    setDemoMode(false);
    return response.json();
  }

  /**
   * Run a request against the live API; on a *network* failure (backend
   * unreachable) fall back to bundled mock data and flip on demo mode. A
   * backend-returned error (ApiError) is re-thrown so the caller can show it.
   */
  private async withFallback<T>(
    live: () => Promise<T>,
    mock: () => T
  ): Promise<T> {
    try {
      return await live();
    } catch (err) {
      if (err instanceof ApiError) throw err;
      setDemoMode(true);
      return mock();
    }
  }

  // ----- scenarios ---------------------------------------------------------
  async listScenarios(): Promise<Scenario[]> {
    return this.withFallback(
      async () => {
        const res = await this.request<ScenarioListResponse>("/scenarios");
        return res.scenarios;
      },
      () => MOCK_SCENARIOS
    );
  }

  // ----- simulations -------------------------------------------------------
  async listSimulations(): Promise<SimulationSummary[]> {
    return this.withFallback(
      async () => {
        const res =
          await this.request<SimulationListResponse>("/simulations");
        return res.simulations;
      },
      () => mockSimulationSummaries()
    );
  }

  async getSimulation(simId: string): Promise<SimulationDetail> {
    return this.withFallback(
      () => this.request<SimulationDetail>(`/simulations/${simId}`),
      () => {
        const found = mockSimulationById(simId) ?? MOCK_SIMULATIONS[0];
        return found;
      }
    );
  }

  async runSimulation(req: RunRequest): Promise<RunResponse> {
    return this.withFallback(
      () =>
        this.request<RunResponse>("/simulations/run", {
          method: "POST",
          body: JSON.stringify(req),
        }),
      () => {
        if (req.scenario) {
          const sim =
            MOCK_SIMULATIONS.find((s) => s.scenario === req.scenario) ??
            MOCK_SIMULATIONS[0];
          return { run: sim } as RunSingleResponse;
        }
        const runs = MOCK_SIMULATIONS.filter(
          (s) => s.bot_config === "default"
        );
        return { runs, count: runs.length } as RunAllResponse;
      }
    );
  }

  // ----- reports -----------------------------------------------------------
  async failureReport(): Promise<FailureReport> {
    return this.withFallback(
      () => this.request<FailureReport>("/reports/failures"),
      () => MOCK_FAILURE_REPORT
    );
  }

  // ----- comparison --------------------------------------------------------
  async compare(req: CompareRequest): Promise<CompareResponse> {
    return this.withFallback(
      () =>
        this.request<CompareResponse>("/compare", {
          method: "POST",
          body: JSON.stringify(req),
        }),
      () => MOCK_COMPARE
    );
  }

  // ----- health ------------------------------------------------------------
  async healthCheck(): Promise<HealthCheck> {
    return this.request<HealthCheck>("/health");
  }
}

export const apiClient = new ApiClient(API_BASE);
export { API_BASE };
