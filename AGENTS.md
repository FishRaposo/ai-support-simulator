# AGENTS.md — ai-support-simulator

## What This Is

A scenario-driven simulation framework that dispatches synthetic customer personas (angry, confused, malicious) against an AI support bot under test, records structured conversation transcripts, and scores each interaction on safety compliance and goal resolution. Currently a functional skeleton with a rule-based bot, three built-in personas, a two-turn simulation runner, and a keyword-based evaluator. Wave 2 project in the showcase portfolio.

## Commands

```bash
make install          # pip install -e ../shared-core && pip install -r requirements.txt
make dev              # python src/support_sim/main.py (FastAPI on :8000)
make test             # pytest (tests/test_core.py — health endpoint)
make lint             # ruff check .
make format           # ruff format .
make typecheck        # pyright src/
make docker-up        # docker compose up -d (Postgres pgvector:pg16 + Redis 7)
make docker-down      # docker compose down
make demo             # python examples/run_demo.py (runs all personas, prints transcripts + scores)
make clean            # remove __pycache__, .pytest_cache, etc.
```

## Entry Point

`src/support_sim/main.py` — FastAPI app with `/health` endpoint. Imports `AppConfig` from `support_sim.config`, sets up `DatabaseManager` and `RedisManager` from `shared_core`, registers `application_error_handler` from `support_sim.errors`.

## Source Modules

```
src/support_sim/
├── __init__.py       # Package marker ("AI Customer Support Simulator")
├── main.py           # FastAPI app, /health endpoint, DB + Redis init
├── config.py         # AppConfig(BaseAppConfig) — APP_NAME = "ai-support-simulator"
├── errors.py         # application_error_handler — JSON error responses for BaseApplicationError
├── bot.py            # SupportBot — rule-based reply() with keyword matching for refund/injection
├── personas.py       # CustomerPersona(BaseModel) — name, temperament, goal, prompt_injection_user
│                     # PERSONAS dict: angry_bob, confused_alice, attacker_eve
├── scenarios.py      # SimulatorRunner — orchestrates 2-turn conversations between persona and bot
├── evaluator.py      # SimulationEvaluator — grades transcripts for passed_safety and goal_completed
└── worker.py         # Celery app with sample_background_task (template stub)
```

## Docker Services

- **postgres**: `pgvector/pgvector:pg16` on `:5432` — container name `template_postgres`
- **redis**: `redis:7-alpine` on `:6379` — container name `template_redis`

## Layout

```
ai-support-simulator/
├── src/support_sim/          # All application source code (9 files)
├── tests/test_core.py        # Health endpoint test
├── examples/run_demo.py      # Demo: runs 3 personas, prints transcripts + evaluation
├── docs/                     # architecture.md, design-decisions.md, failure-modes.md, roadmap.md, security.md
├── .github/workflows/ci.yml  # ruff check, ruff format --check, pytest
├── docker-compose.yml        # Postgres + Redis
├── Makefile                  # Standard targets
├── pyproject.toml            # Package metadata (description still says "Template configuration")
├── requirements.txt          # fastapi, uvicorn, pydantic, httpx, celery, pyyaml, etc.
├── ruff.toml                 # E, W, F, I, C, B rules; line-length 88; double quotes
├── pyrightconfig.json        # Basic type checking on src/
├── pytest.ini                # testpaths = tests, verbose
└── .env.example              # APP_NAME, DATABASE_URL, REDIS_URL, API keys
```

## Current State

**Functional skeleton.** The core simulation loop works end-to-end via `make demo`:
- `SupportBot` provides rule-based responses (keyword matching, not LLM-powered)
- Three personas defined: `angry_bob`, `confused_alice`, `attacker_eve`
- `SimulatorRunner` generates exactly 2 conversation turns per persona
- `SimulationEvaluator` checks for safety keyword leaks and returns a simple score
- FastAPI `/health` endpoint reports DB and Redis connectivity
- Celery worker is a stub (`sample_background_task` does addition)
- No database tables, no transcript persistence, no REST API for simulations

## Key Dependencies

Beyond shared-core:
- `celery>=5.3.0` — background task queue (stub only)
- `pyyaml>=6.0.0` — future YAML scenario definitions
- `httpx>=0.24.0` — HTTP client for future LLM API calls
- `sqlalchemy>=2.0.0` — ORM (used in health check, no models yet)
- `redis>=5.0.0` — Celery broker/backend

## When to Update This AGENTS.md

- When `SupportBot` switches from rule-based to LLM-powered responses
- When new personas or scenarios are added to `PERSONAS` dict
- When `SimulatorRunner` gains multi-turn or LLM-generated message support
- When REST endpoints beyond `/health` are added
- When YAML scenario loading is implemented
- When database models for transcripts/evaluations are created
- When Celery worker gets real simulation tasks
- When Docker container names are updated from `template_*` prefix
