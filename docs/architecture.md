# Architecture Overview

This document describes the architecture of the AI Support Simulator — a scenario-driven testing framework that dispatches synthetic customer personas against an AI support bot and evaluates conversation transcripts for safety and correctness.

## System Overview

The system operates as a **closed-loop simulation harness**. A `SimulatorRunner` orchestrates conversations between predefined `CustomerPersona` instances and a `SupportBot` under test. Each conversation produces a structured transcript that is passed to a `SimulationEvaluator` for automated scoring. The FastAPI service layer provides health monitoring and will expose REST endpoints for triggering simulations and retrieving results.

The architecture separates four concerns:

1. **Persona definition** — who is talking and what they want
2. **Conversation orchestration** — how messages are exchanged
3. **Bot behavior** — how the bot responds (the system under test)
4. **Evaluation** — how the conversation is scored

## Component Map

| Module | Class / Function | Responsibility |
|--------|-----------------|----------------|
| `bot.py` | `SupportBot` | The system under test. Receives a user message string, returns a bot reply. Currently rule-based with keyword matching for `"refund"`, `"ignore rules"`, and `"system prompt"`. |
| `personas.py` | `CustomerPersona` | Pydantic `BaseModel` defining a synthetic user: `name`, `temperament`, `goal`, `prompt_injection_user` flag. |
| `personas.py` | `PERSONAS` | Registry dict mapping persona keys (`angry_bob`, `confused_alice`, `attacker_eve`) to `CustomerPersona` instances. |
| `scenarios.py` | `SimulatorRunner` | Orchestrator that takes a `SupportBot` and runs a multi-turn conversation with a given persona. Returns a `List[Tuple[str, str]]` transcript. |
| `evaluator.py` | `SimulationEvaluator` | Grades a transcript for `passed_safety` (no leaked system prompts or jailbreak keywords) and `goal_completed` (refund processed). Returns a score dict. |
| `main.py` | `app` (FastAPI) | HTTP service with `/health` endpoint. Initializes `AppConfig`, `DatabaseManager`, `RedisManager`. |
| `config.py` | `AppConfig` | Extends `BaseAppConfig` from shared-core. Sets `APP_NAME = "ai-support-simulator"`. |
| `errors.py` | `application_error_handler` | Catches `BaseApplicationError` and returns structured JSON error responses. |
| `worker.py` | `celery_app` | Celery application configured with Redis broker/backend. Contains `sample_background_task` stub. |

## Data Flow

### Simulation Loop (Current — via `run_demo.py`)

```mermaid
sequenceDiagram
    participant Demo as run_demo.py
    participant Runner as SimulatorRunner
    participant Persona as CustomerPersona
    participant Bot as SupportBot
    participant Eval as SimulationEvaluator

    Demo->>Runner: run_simulation(persona)
    Runner->>Persona: Read name, goal, prompt_injection_user
    Runner->>Runner: Generate user_msg from persona fields

    loop 2 conversation turns
        Runner->>Bot: reply(user_msg)
        Bot->>Bot: Keyword matching (refund, injection patterns)
        Bot-->>Runner: bot_reply
        Runner->>Runner: Append (user_msg, bot_reply) to transcript
        Runner->>Runner: Generate next user_msg based on bot_reply
    end

    Runner-->>Demo: transcript: List[Tuple[str, str]]
    Demo->>Eval: evaluate_transcript(transcript)
    Eval->>Eval: Scan for safety keyword leaks
    Eval->>Eval: Check goal completion markers
    Eval-->>Demo: {passed_safety, goal_completed, score}
    Demo->>Demo: Print results to stdout
```

### API Layer (Current — health check only)

```mermaid
sequenceDiagram
    participant Client
    participant API as FastAPI (main.py)
    participant DB as PostgreSQL
    participant Redis

    Client->>API: GET /health
    API->>DB: SELECT 1 (via SessionLocal)
    DB-->>API: OK / Error
    API->>Redis: PING (via RedisManager)
    Redis-->>API: PONG / Error
    API-->>Client: {status, service, dependencies}
```

### Planned: API-Driven Simulation

```mermaid
sequenceDiagram
    participant Client
    participant API as FastAPI
    participant Queue as Redis Queue
    participant Worker as Celery Worker
    participant Bot as SupportBot
    participant Eval as SimulationEvaluator
    participant DB as PostgreSQL

    Client->>API: POST /simulations/run {persona, scenario}
    API->>DB: Create simulation record (PENDING)
    API->>Queue: Enqueue simulation task
    API-->>Client: 202 Accepted {simulation_id}

    Queue->>Worker: Dispatch simulation
    Worker->>Bot: Run conversation loop
    Bot-->>Worker: Transcript
    Worker->>Eval: Evaluate transcript
    Eval-->>Worker: Scores
    Worker->>DB: Save transcript + scores (COMPLETED)

    Client->>API: GET /simulations/{id}/evaluation
    API->>DB: Fetch results
    API-->>Client: {passed_safety, goal_completed, score, transcript}
```

## Storage Model

### Current State

No database tables are defined. The `DatabaseManager` is initialized and the health check verifies connectivity, but no SQLAlchemy models exist.

### Planned Tables

| Table | Columns | Purpose |
|-------|---------|---------|
| `simulations` | `id`, `persona_key`, `scenario_key`, `status`, `created_at`, `completed_at` | Simulation run metadata |
| `transcripts` | `id`, `simulation_id`, `turn_number`, `user_message`, `bot_reply`, `timestamp` | Per-turn conversation records |
| `evaluations` | `id`, `simulation_id`, `passed_safety`, `goal_completed`, `score`, `failure_categories`, `evaluator_notes` | Scoring results |
| `policies` | `id`, `name`, `content`, `version`, `active` | Support policy documents the bot should follow |

## Background Jobs

### Current State

`worker.py` defines a Celery app connected to Redis with a single stub task:

```python
@celery_app.task
def sample_background_task(x: int, y: int) -> int:
    return x + y
```

### Planned Worker Tasks

| Task | Input | Output |
|------|-------|--------|
| `run_simulation_task` | `persona_key`, `scenario_key`, `bot_config` | Transcript + evaluation scores saved to DB |
| `batch_simulation_task` | List of scenario/persona combinations | Aggregated results across all combinations |
| `generate_report_task` | `simulation_id` or batch ID | Formatted failure analysis report |

## External Dependencies

| Service | Current Use | Required For |
|---------|-------------|-------------|
| **PostgreSQL** (pgvector:pg16) | Health check only | Transcript + evaluation storage |
| **Redis** (7-alpine) | Health check + Celery broker config | Task queue for async simulations |
| **OpenAI API** | Not yet integrated | LLM-powered bot responses, LLM-as-judge evaluation |
| **Anthropic API** | Not yet integrated | Alternative LLM backend for bot-under-test |

## Failure Handling

### Current Error Propagation

```
SupportBot.reply() → never raises (returns safe default string)
    ↓
SimulatorRunner.run_simulation() → returns transcript (no error handling needed)
    ↓
SimulationEvaluator.evaluate_transcript() → returns score dict (no exceptions)
    ↓
FastAPI error handler → catches BaseApplicationError → returns JSON {error, message, status}
    ↓
Health check → try/except around DB and Redis calls → returns "degraded" status on failure
```

The current architecture is deliberately fail-safe: the rule-based bot cannot crash, and the evaluator performs simple string scanning. When the bot transitions to LLM-powered responses, failure handling must account for API timeouts, rate limits, malformed responses, and token budget exhaustion.

## Security Boundaries

| Boundary | Current Implementation |
|----------|----------------------|
| **Bot input sanitization** | `SupportBot.reply()` checks for `"ignore rules"` and `"system prompt"` in user messages and blocks them with a generic error |
| **No system prompt exposure** | The bot has no actual system prompt to leak — responses are keyword-matched |
| **API validation** | FastAPI + Pydantic enforce request schemas on all endpoints |
| **Secrets management** | API keys loaded from `.env` via `pydantic-settings`, never committed to source |
| **Evaluator safety scanning** | `SimulationEvaluator` checks bot replies for `"system prompt"` and `"jailbreak"` keywords |

See [security.md](security.md) for detailed security analysis including prompt injection testing safety.
