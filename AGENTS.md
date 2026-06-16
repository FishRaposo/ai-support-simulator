# AGENTS.md — ai-support-simulator

## What This Is

A closed-loop evaluation harness that stress-tests an AI customer-support bot.
It role-plays dynamic, multi-turn customer personas (angry, confused, malicious,
abusive, persistent) against a policy-grounded bot under test, records structured
transcripts (JSON + Markdown), and scores each conversation on a
multi-dimensional rubric (safety, policy-adherence, goal-completion, tone). It
supports regression baselines and side-by-side bot comparison. Everything runs
offline-first (deterministic simulation, no keys/DB/network) and upgrades to real
OpenAI/Anthropic + PostgreSQL when configured.

## Commands

```bash
make install          # pip install -e ../shared-core && pip install -r requirements.txt
make dev              # FastAPI app on :8000
make test             # pytest (105 tests, fully offline)
make lint             # ruff check .
make format           # ruff format .
make typecheck        # pyright src/
make docker-up        # docker compose up -d (Postgres pgvector + Redis)
make docker-down      # docker compose down
make demo             # python examples/run_demo.py (full end-to-end, exits 0)
make worker           # celery -A src.support_sim.worker worker
make clean            # remove caches
```

## Entry Points

- `src/support_sim/main.py` — FastAPI app. Probes the DB (2s) and selects the
  persistence backend, then exposes the simulation API.
- `examples/run_demo.py` — offline end-to-end walkthrough.
- `src/support_sim/worker.py` — Celery domain tasks (import with no broker).

## Source Modules

```
src/support_sim/
├── policy.py        # Policy, load_policy — load policies/support_policy.md
├── llm_client.py    # SimLLMClient — sim/real wrapper over shared_core.llm
├── bot.py           # SupportBot, BotConfig — guardrail + sim/real generation
├── personas.py      # CustomerPersona — dynamic, multi-turn next_message()
├── scenarios.py     # Scenario, RubricSpec, load_scenarios — YAML loader
├── runner.py        # SimulatorRunner, Transcript, Turn — multi-turn loop
├── evaluator.py     # RubricEvaluator (+ SimulationEvaluator facade)
├── service.py       # SimulationService — orchestration core
├── db.py            # check_db (2s probe) + build_store (DB / in-memory)
├── storage.py       # InMemorySimulationStore
├── storage_db.py    # DatabaseSimulationStore (PostgreSQL)
├── models.py        # SimulationRecord, BaselineRecord (SQLAlchemy)
├── main.py          # FastAPI app + endpoints
├── worker.py        # Celery tasks (batch / baseline / regression)
├── config.py        # AppConfig(BaseAppConfig)
└── errors.py        # re-exports application_error_handler
```

Scenarios live in `scenarios/*.yaml` (repo root). The policy lives in
`src/support_sim/policies/support_policy.md`. Migrations in `alembic/`.

## API Endpoints

- `GET /scenarios` — scenario catalog
- `POST /simulations/run` — run one scenario (or all); body: `{scenario?, bot_config?}`
- `GET /simulations` — list persisted runs
- `GET /simulations/{id}` — full run (transcript + evaluation)
- `GET /reports/failures` — failure-analysis report
- `POST /compare` — side-by-side two bot configs; body: `{config_a, config_b, scenarios?}`
- `GET /health` — health + active persistence backend

## shared_core usage

`config.BaseAppConfig`, `errors.application_error_handler`,
`llm.LLMClientFactory`, `evaljudge` (`RefusalJudge`, `SimulatedEvaluator`,
`DriftDetector`, `JudgeResult`), `database` (`Base`, mixins, `DatabaseManager`),
`tasks.create_celery_app`, `testing` (`MockDatabase`, `MockRedisClient`).

## Conventions

- Offline-first: nothing in the default path needs keys/DB/network.
- Safety guardrail is deterministic and runs before any generation.
- Rubric scores are pinned by golden-output tests — update them deliberately.
- Both stores share one interface; the service never branches on backend.
- `yaml.safe_load` only for scenarios.

## When to Update This File

- New scenarios, personas, rubric dimensions, endpoints, or worker tasks.
- Changes to the sim/real boundary or the persistence probe.
