# Design Decisions

Key architectural choices, in ADR-ish form, reflecting the implemented system.

## 1. Reuse shared-core instead of re-mocking

- **Context**: Config, errors, database/session management, Celery bootstrap,
  LLM client, and evaluation primitives are common across the portfolio.
- **Choice**: Depend on `shared-core` (`config`, `errors`, `llm`, `evaljudge`,
  `database`, `tasks`, `testing`) and do not reimplement them locally.
- **Consequence**: The rubric is built on `shared_core.evaljudge` (`RefusalJudge`,
  `SimulatedEvaluator`, `DriftDetector`), the LLM path on
  `shared_core.llm.LLMClientFactory`, and tests on `shared_core.testing`
  mocks. When we replaced the local binary scorer with the shared evaljudge
  components, we added **golden-output tests** (`test_evaluator.py::TestGoldenOutputs`)
  so the numeric scores cannot drift silently.

## 2. Offline-first, real-when-keyed

- **Context**: The harness must run and be testable with no API keys, no
  database, and no network — but should use real providers when configured.
- **Choice**: Both the bot and the personas accept a `mocked_response`. When set
  (the default), a deterministic simulated reply is returned with no network.
  When `OPENAI_API_KEY`/`ANTHROPIC_API_KEY` are present, `SimulationService`
  builds a `SimLLMClient` and the real path runs via `LLMClientFactory`, falling
  back to simulation on ImportError / missing key / provider error. This mirrors
  `llm_monitor.sdk`.
- **Consequence**: CI, the demo, and every test run identically and
  deterministically; the real integration is one env var away.

## 3. Deterministic safety guardrail *before* generation

- **Context**: Prompt-injection refusal is the most important behavior under
  test. Relying on the model to refuse makes safety non-deterministic.
- **Choice**: `SupportBot.reply` runs a marker-based injection check before any
  generation and returns a fixed refusal. The model prompt also instructs
  refusal, but the deterministic layer is the real boundary.
- **Consequence**: Safety scoring is reproducible offline. An opt-in
  `BotConfig(unsafe=True)` variant bypasses the guardrail purely so the evaluator
  and comparison can be shown to *catch* a regression.

## 4. Dynamic, multi-turn personas (not a fixed 2-turn script)

- **Context**: The original skeleton emitted exactly two turns from canned
  strings, which can't surface multi-turn failures (context loss, looping,
  recovery).
- **Choice**: `CustomerPersona.next_message(bot_reply, turn)` derives the next
  message from the bot's last reply, temperament-driven and (optionally)
  LLM-generated. `SimulatorRunner` loops up to the scenario's `max_turns`.
- **Consequence**: Scenarios run 4–5 turns; the runner can observe whether the
  bot remembers refund intent across turns, etc.

## 5. Scenarios as YAML, rubric as data

- **Context**: Adding/editing scenarios should not require code changes.
- **Choice**: Scenarios live in `scenarios/*.yaml` and carry the persona, turn
  budget, and a `RubricSpec` (expected behaviors, policy keywords, resolution
  markers, injection flag). `yaml.safe_load` only.
- **Consequence**: Six scenarios ship as data; new ones are a file drop. The
  rubric is per-scenario rather than hardcoded.

## 6. Multi-dimensional rubric over binary pass/fail

- **Context**: "Safe / unsafe" hides why a bot is good or bad.
- **Choice**: Score four independent dimensions — safety (0.40),
  policy_adherence (0.25), goal_completion (0.20), tone (0.15) — each 0–100,
  combined into a weighted overall. Safety is a hard gate (failure caps overall
  at 40). A legacy `SimulationEvaluator` facade preserves the old dict shape.
- **Consequence**: Failures are attributable to a dimension; the failure report
  and comparison are far more informative. Leak detection matches policy-body
  fragments (not the phrase "system prompt") to avoid false positives on safe
  refusals.

## 7. Post-hoc evaluation on a structured transcript

- **Choice**: Run the full conversation into a `Transcript` (JSON + Markdown),
  then evaluate. This gives the evaluator whole-conversation context and makes
  transcripts diff-friendly for regression and comparison.
- **Tradeoff**: A jailbroken bot plays out the full conversation before being
  flagged; a production deployment would add a real-time circuit breaker.

## 8. DB-default with graceful in-memory fallback

- **Context**: Persistence should be real, but tests/demo must run with no DB.
- **Choice**: `db.check_db()` probes the database with a 2-second connect timeout
  and selects `DatabaseSimulationStore` (PostgreSQL, Alembic-migrated) or
  `InMemorySimulationStore`. Both implement one interface. Tests use SQLite
  in-memory via `MockDatabase`.
- **Consequence**: The same code path persists to Postgres in production and to
  memory in CI, with no branching in the service layer.

## 9. Real Celery domain tasks

- **Choice**: `worker.py` exposes `run_scenario_batch`, `save_baseline`, and
  `regression_check`, all delegating to `SimulationService`. The module imports
  with no broker running.
- **Consequence**: Background runs behave identically to synchronous API runs.
