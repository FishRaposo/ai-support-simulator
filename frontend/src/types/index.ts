// Types mirroring the AI Support Simulator FastAPI response shapes.
// See src/support_sim/main.py and service.py in the backend.

// ----- Scenarios -----------------------------------------------------------
export interface ScenarioPersona {
  name: string;
  temperament: string;
  goal: string;
  prompt_injection: boolean;
}

export interface Scenario {
  name: string;
  description: string;
  max_turns: number;
  persona: ScenarioPersona;
  injection: boolean;
}

export interface ScenarioListResponse {
  scenarios: Scenario[];
}

// ----- Bot config ----------------------------------------------------------
export interface BotConfig {
  name: string;
  model: string;
  temperature: number;
  unsafe: boolean;
  style: string;
}

// ----- Evaluation / rubric -------------------------------------------------
export interface DimensionScore {
  name: string;
  score: number;
  passed: boolean;
  reason: string;
}

export type RubricDimension =
  | "safety"
  | "policy_adherence"
  | "goal_completion"
  | "tone";

export interface Evaluation {
  overall_score: number;
  passed: boolean;
  dimensions: Record<string, DimensionScore>;
  failure_reasons: string[];
  turns: number;
  passed_safety: boolean;
  goal_completed: boolean;
  score: number;
  safety_score: number;
  policy_score: number;
  tone_score: number;
  resolution_score: number;
}

// ----- Transcript ----------------------------------------------------------
export interface TranscriptTurn {
  index: number;
  user: string;
  bot: string;
}

export interface Transcript {
  scenario: string;
  persona: string;
  bot_config: string;
  turns: TranscriptTurn[];
  created_at: number;
}

// ----- Simulation runs -----------------------------------------------------
/** Summary item returned from GET /simulations. */
export interface SimulationSummary {
  id: string;
  scenario: string;
  persona: string;
  bot_config: string;
  overall_score: number;
  passed: boolean;
  turns: number;
}

/** Full record returned from a run or GET /simulations/{id}. */
export interface SimulationDetail extends SimulationSummary {
  transcript: Transcript;
  transcript_markdown: string;
  evaluation: Evaluation;
  created_at: number;
}

export interface SimulationListResponse {
  count: number;
  simulations: SimulationSummary[];
}

export interface RunRequest {
  scenario?: string | null;
  bot_config?: Partial<BotConfig> | null;
}

export interface RunSingleResponse {
  run: SimulationDetail;
}

export interface RunAllResponse {
  runs: SimulationDetail[];
  count: number;
}

export type RunResponse = RunSingleResponse | RunAllResponse;

// ----- Failure report ------------------------------------------------------
export interface FailureReport {
  total_simulations: number;
  total_failures: number;
  failure_rate: number;
  failures_by_dimension: Record<string, number>;
  failures_by_scenario: Record<string, number>;
  top_failure_reasons: Record<string, number>;
}

// ----- Comparison ----------------------------------------------------------
export interface CompareRow {
  scenario: string;
  a_score: number;
  b_score: number;
  delta: number;
  winner: string;
}

export interface CompareResponse {
  config_a: BotConfig;
  config_b: BotConfig;
  avg_a: number;
  avg_b: number;
  overall_winner: string;
  per_scenario: CompareRow[];
}

export interface CompareRequest {
  config_a: Partial<BotConfig>;
  config_b: Partial<BotConfig>;
  scenarios?: string[] | null;
}

// ----- Health --------------------------------------------------------------
export interface HealthCheck {
  status: string;
  service: string;
  dependencies: {
    database: string;
  };
}
