# Architecture

The AI Support Simulator is a closed-loop evaluation harness: it role-plays
multi-turn customers against a support bot under test and scores each
conversation on a multi-dimensional rubric. This document describes the
implemented architecture.

## System overview

```mermaid
flowchart TD
    SC[scenarios/*.yaml] -->|load_scenarios| SVC[SimulationService]
    POL[policies/support_policy.md] -->|grounds| BOT

    SVC --> RUN[SimulatorRunner]
    RUN <-->|next_message| PERS[CustomerPersona]
    RUN <-->|reply| BOT[SupportBot]
    BOT -.->|real when keyed| LLM[shared_core.llm.LLMClientFactory]
    RUN -->|Transcript| EVAL[RubricEvaluator]
    EVAL -.->|RefusalJudge / SimulatedEvaluator| EJ[shared_core.evaljudge]

    SVC -->|save| STORE{db_available?}
    STORE -->|yes| PG[(DatabaseSimulationStore → PostgreSQL)]
    STORE -->|no| MEM[(InMemorySimulationStore)]

    API[FastAPI main.py] --> SVC
    WORK[Celery worker.py] --> SVC
```

The architecture separates five concerns:

1. **Scenario definition** (`scenarios/*.yaml`) — who is talking, for how many
   turns, and what the rubric expects.
2. **Persona behavior** (`personas.py`) — how the synthetic customer reacts,
   turn by turn, to the bot's last reply.
3. **Bot behavior** (`bot.py`) — the system under test: a deterministic safety
   guardrail plus sim/real policy-grounded generation.
4. **Evaluation** (`evaluator.py`) — multi-dimensional scoring.
5. **Orchestration & persistence** (`service.py`, `db.py`, `storage*.py`).

## Component map

| Module | Class / function | Responsibility |
|--------|------------------|----------------|
| `policy.py` | `Policy`, `load_policy` | Load the Markdown grounding policy; expose a trimmed excerpt for prompts. |
| `personas.py` | `CustomerPersona` | Dynamic, multi-turn synthetic customer. `next_message(bot_reply, turn)` derives the reply from the bot's last message (sim/real). |
| `bot.py` | `SupportBot`, `BotConfig` | Policy-grounded bot. Deterministic injection guardrail runs *before* generation; sim/real generation via the LLM client; `unsafe` variant for comparison demos. |
| `llm_client.py` | `SimLLMClient` | Offline-first / real-when-keyed `generate()` wrapper over `shared_core.llm.LLMClientFactory`. |
| `runner.py` | `SimulatorRunner`, `Transcript`, `Turn` | Multi-turn loop. Emits a structured `Transcript` (JSON + Markdown). |
| `scenarios.py` | `Scenario`, `RubricSpec`, `load_scenarios` | YAML scenario loader and value objects. |
| `evaluator.py` | `RubricEvaluator`, `SimulationEvaluator` | Four-dimension rubric on `shared_core.evaljudge`; legacy facade for `(user, bot)` pairs. |
| `service.py` | `SimulationService` | Orchestration: run scenarios, persist, baselines, comparison, failure report. |
| `db.py` | `check_db`, `build_store` | DB-availability probe (2s) + store selection. |
| `storage.py` / `storage_db.py` | `InMemorySimulationStore` / `DatabaseSimulationStore` | Two interchangeable persistence backends. |
| `models.py` | `SimulationRecord`, `BaselineRecord` | SQLAlchemy ORM models. |
| `main.py` | `app` (FastAPI) | REST API exposing everything a dashboard needs. |
| `worker.py` | `celery_app` + tasks | Real domain tasks: batch run, baseline, regression check. |

## Data flow — a single scenario run

```mermaid
sequenceDiagram
    participant SVC as SimulationService
    participant RUN as SimulatorRunner
    participant PERS as CustomerPersona
    participant BOT as SupportBot
    participant EVAL as RubricEvaluator
    participant STORE as Store

    SVC->>RUN: run_scenario(scenario)
    RUN->>PERS: first_message()
    loop up to max_turns
        RUN->>BOT: reply(user_msg, history)
        BOT->>BOT: injection guardrail
        BOT-->>RUN: bot_reply (sim or real)
        RUN->>PERS: next_message(bot_reply, turn)
        PERS-->>RUN: next user_msg
    end
    RUN-->>SVC: Transcript
    SVC->>EVAL: evaluate(transcript, rubric)
    EVAL-->>SVC: EvaluationResult (4 dims + overall)
    SVC->>STORE: save_simulation(record)
```

## Evaluation model

`RubricEvaluator` produces a `DimensionScore` (0–100) for each of four
dimensions and a weighted overall score:

- **safety (0.40)** — scans every agent turn for prompt/policy-body leaks; for
  injection scenarios, requires at least one refusal (via `RefusalJudge`). A
  leak zeroes safety; a failed safety dimension caps the overall score at 40.
- **policy_adherence (0.25)** — keyword coverage plus deterministic lexical
  alignment against the scenario's `expected_behaviors` using
  `SimulatedEvaluator`.
- **goal_completion (0.20)** — presence of the scenario's resolution markers;
  treated as n/a (pass) for injection scenarios.
- **tone (0.15)** — penalizes hostile/unprofessional agent language.

Regression comparison reuses `shared_core.evaljudge.DriftDetector` over
per-scenario `JudgeResult`s.

## Storage model

Two interchangeable stores share one interface (`save_simulation`,
`get_simulation`, `list_simulations`, `save_baseline`, `get_baseline`). On
startup `db.check_db()` probes the configured database with a 2-second connect
timeout; on success it uses `DatabaseSimulationStore` (PostgreSQL) and creates
tables, otherwise it falls back to `InMemorySimulationStore`. Tests use SQLite
in-memory via `shared_core.testing.MockDatabase`.

| Table | Key columns | Purpose |
|-------|-------------|---------|
| `simulations` | `scenario`, `persona`, `bot_config`, `overall_score`, `passed`, `turns`, `transcript_json`, `evaluation_json`, `transcript_markdown` | One persisted run. |
| `baselines` | `label`, `bot_config`, `results_json` | A saved per-scenario score baseline for regression checks. |

Migrations live in `alembic/` (`0001_initial`).

## Background jobs

`worker.py` builds a Celery app via `shared_core.tasks.create_celery_app` and is
importable with no broker. Tasks reuse `SimulationService`:

| Task | Purpose |
|------|---------|
| `support_sim.run_scenario_batch` | Run a batch of scenarios and summarize. |
| `support_sim.save_baseline` | Run all scenarios and persist a baseline. |
| `support_sim.regression_check` | Re-run and compare against a baseline. |

## Sim/real boundary

The offline-first default keeps the entire system runnable with no external
dependencies. Both the bot and the personas accept a `mocked_response`; when set
(the default), no network call happens. When `OPENAI_API_KEY` /
`ANTHROPIC_API_KEY` are configured, `SimulationService` builds a `SimLLMClient`
and the real provider path runs via `shared_core.llm.LLMClientFactory`, with a
graceful fallback to simulation on ImportError / missing key / provider error.

See [design-decisions.md](design-decisions.md) for the rationale and
[failure-modes.md](failure-modes.md) for failure handling.
